"""Durable worker for fresh, process-local checkouts."""

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import httpx
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_engine
from app.evidence import CheckEvidence, ExecutionEvidence, Verdict
from app.records import Run
from app.sandbox import checkout_sandbox
from app.schemas import Contract, Experiment
from app.verification import AssertionResult, evaluate

LEASE_SECONDS = 150
QUEUE_LOCK = 614973208
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Lease:
    run_id: UUID
    token: UUID
    snapshot: dict


def claim(db: Session) -> Lease | None:
    if db.get_bind().dialect.name != "postgresql":
        raise RuntimeError("Worker requires PostgreSQL")
    db.execute(select(func.pg_advisory_xact_lock(QUEUE_LOCK)))
    now = datetime.now(UTC)
    active = db.scalar(
        select(Run).where(Run.status == "running").limit(1).with_for_update()
    )
    if active is not None:
        if active.lease_until is None or active.lease_until <= now:
            # A process-local sandbox has no external side effects to clean up.
            active.status = "error"
            active.verdict = "inconclusive"
            active.finished_at = now
            active.lease_token = None
            active.lease_until = None
        return None
    run = db.scalar(
        select(Run)
        .where(Run.status == "queued")
        .order_by(Run.created_at, Run.id)
        .limit(1)
        .with_for_update()
    )
    if run is None:
        return None
    token = uuid4()
    run.status = "running"
    run.started_at = now
    run.lease_token = token
    run.lease_until = now + timedelta(seconds=LEASE_SECONDS)
    return Lease(run.id, token, run.snapshot)


def finish(db: Session, lease: Lease, status: str, evidence: ExecutionEvidence) -> bool:
    run = db.scalar(
        select(Run)
        .where(
            Run.id == lease.run_id,
            Run.status == "running",
            Run.lease_token == lease.token,
            Run.lease_until > func.now(),
        )
        .with_for_update()
    )
    if run is None:
        return False
    if run.cancel_requested:
        status, evidence = "cancelled", ExecutionEvidence()
    run.status = status
    run.verdict = evidence.verdict
    run.evidence = evidence.model_dump(mode="json")
    run.finished_at = datetime.now(UTC)
    run.lease_token = None
    run.lease_until = None
    return True


def response_is_compatible(response: httpx.Response | None) -> bool:
    if response is None or not response.is_success:
        return False
    try:
        body = response.json()
    except ValueError:
        return False
    return isinstance(body, dict) and type(body.get("accepted")) is bool


async def execute(snapshot: dict) -> ExecutionEvidence:
    experiment = Experiment.model_validate(snapshot["experiment"])
    contract = Contract.model_validate(snapshot["contract"])
    if experiment.fixture != "checkout":
        return ExecutionEvidence()
    observed: list[str] = []
    async with checkout_sandbox(experiment.faults, observed) as client:

        async def send_order(number: int) -> httpx.Response | None:
            try:
                return await client.post(f"/orders/{number}", timeout=0.5)
            except httpx.TimeoutException:
                return None

        async with asyncio.timeout(experiment.timeout_seconds):
            responses = await asyncio.gather(
                *(send_order(number) for number in range(experiment.concurrency))
            )
            state = await client.get("/observations")
            state.raise_for_status()
            observations = state.json()
    observations["compatible_responses"] = sum(
        response_is_compatible(response) for response in responses
    )
    checks = [
        CheckEvidence(
            rule_index=index,
            result=evaluate(
                observations[rule.observation], rule.expected, rule.operator
            )
            if rule.observation in observations
            else AssertionResult(
                verdict="inconclusive", reason="Observation unavailable"
            ),
        )
        for index, rule in enumerate(contract.rules)
    ]
    verdicts = {check.result.verdict for check in checks}
    verdict: Verdict = "passed"
    if (experiment.faults and not observed) or "inconclusive" in verdicts:
        verdict = "inconclusive"
    elif "failed" in verdicts:
        verdict = "failed"
    return ExecutionEvidence(
        verdict=verdict,
        fault_type=experiment.faults[0].type if experiment.faults else None,
        fault_hits=len(observed),
        response_count=len(responses),
        response_timeouts=sum(response is None for response in responses),
        assertions=checks,
    )


def claim_next() -> Lease | None:
    with Session(get_engine()) as db, db.begin():
        return claim(db)


def finish_run(lease: Lease, status: str, evidence: ExecutionEvidence) -> None:
    with Session(get_engine()) as db, db.begin():
        finish(db, lease, status, evidence)


def lease_is_active(lease: Lease) -> bool:
    with Session(get_engine()) as db:
        return (
            db.scalar(
                select(Run.id).where(
                    Run.id == lease.run_id,
                    Run.status == "running",
                    Run.lease_token == lease.token,
                    Run.lease_until > func.now(),
                    Run.cancel_requested.is_(False),
                )
            )
            is not None
        )


async def run_until_cancelled(lease: Lease) -> tuple[str, ExecutionEvidence]:
    task = asyncio.create_task(execute(lease.snapshot))
    try:
        while not task.done():
            if not await asyncio.to_thread(lease_is_active, lease):
                return "cancelled", ExecutionEvidence()
            await asyncio.wait({task}, timeout=0.2)
        return "completed", task.result()
    finally:
        if not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


async def serve() -> None:
    while True:
        try:
            lease = await asyncio.to_thread(claim_next)
            if lease is not None:
                try:
                    status, evidence = await run_until_cancelled(lease)
                except Exception:  # noqa: BLE001 - contain errors at the worker boundary.
                    logger.warning("Run %s could not complete", lease.run_id)
                    await asyncio.to_thread(
                        finish_run, lease, "error", ExecutionEvidence()
                    )
                else:
                    await asyncio.to_thread(finish_run, lease, status, evidence)
                continue
        except Exception:  # noqa: BLE001 - contain errors at the worker boundary.
            logger.warning("Worker could not update the execution queue")
        await asyncio.sleep(1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(serve())
