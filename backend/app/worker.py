"""Durable worker for fresh, process-local checkouts."""

import asyncio
import logging
from contextlib import nullcontext, suppress
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import httpx
from opentelemetry import trace
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.business import WORKLOADS, ecommerce, wallet
from app.database import get_engine
from app.evidence import CheckEvidence, ExecutionEvidence, Verdict
from app.records import Run
from app.sandbox import checkout_sandbox, fixture_sandbox
from app.schemas import Contract, Experiment
from app.tcp_faults import ProxyCleanupError, reset_proxy
from app.verification import AssertionResult, evaluate

LEASE_SECONDS = 150
QUEUE_LOCK = 614973208
logger = logging.getLogger(__name__)
tracer = trace.get_tracer("crashlab.worker")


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
    if run.cancel_requested and status != "error":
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
    if experiment.fixture is None:
        return ExecutionEvidence()
    if experiment.scenario is not None:
        workload = WORKLOADS[experiment.scenario]
        if experiment.fixture != workload.fixture or experiment.faults:
            return ExecutionEvidence()
        defect = experiment.scenario if experiment.seeded_defect else None
        fixture = (
            ecommerce(defect) if workload.fixture == "checkout" else wallet(defect)
        )
        async with (
            fixture_sandbox(fixture) as client,
            asyncio.timeout(experiment.timeout_seconds),
        ):
            if workload.parallel:
                responses = await asyncio.gather(
                    *(client.post(path) for path in workload.requests)
                )
            else:
                responses = [await client.post(path) for path in workload.requests]
            for response in responses:
                response.raise_for_status()
            state = await client.get("/observations")
            state.raise_for_status()
        return assess(contract, state.json(), response_count=len(responses))
    return await execute_checkout(experiment, contract)


async def execute_checkout(
    experiment: Experiment, contract: Contract
) -> ExecutionEvidence:
    observed: list[str] = []
    tcp_reset = bool(experiment.faults and experiment.faults[0].type == "reset")
    timeouts = 0
    connection_errors = 0
    async with checkout_sandbox(
        [] if tcp_reset else experiment.faults, observed
    ) as client:

        async def send_order(
            transport: httpx.AsyncClient, number: int
        ) -> httpx.Response | None:
            nonlocal timeouts, connection_errors
            try:
                return await transport.post(f"/orders/{number}", timeout=0.5)
            except httpx.TimeoutException:
                timeouts += 1
                return None
            except (httpx.ReadError, httpx.WriteError, httpx.RemoteProtocolError):
                if not tcp_reset:
                    raise
                connection_errors += 1
                return None

        async with asyncio.timeout(experiment.timeout_seconds):
            if tcp_reset:
                (await client.get("/observations")).raise_for_status()
            transport_context = (
                reset_proxy(client.base_url) if tcp_reset else nullcontext(client)
            )
            async with transport_context as transport:
                responses = await asyncio.gather(
                    *(
                        send_order(transport, number)
                        for number in range(experiment.concurrency)
                    )
                )
            state = await client.get("/observations")
            state.raise_for_status()
            observations = state.json()
    if tcp_reset:
        observed = ["reset"] * connection_errors
    observations["compatible_responses"] = sum(
        response_is_compatible(response) for response in responses
    )
    return assess(
        contract,
        observations,
        response_count=len(responses),
        fault_type=experiment.faults[0].type if experiment.faults else None,
        fault_hits=len(observed),
        timeouts=timeouts,
        connection_errors=connection_errors,
    )


def assess(
    contract: Contract,
    observations: dict,
    *,
    response_count: int,
    fault_type=None,
    fault_hits: int = 0,
    timeouts: int = 0,
    connection_errors: int = 0,
) -> ExecutionEvidence:
    checks = [
        CheckEvidence(
            rule_index=index,
            observed_value=observations.get(rule.observation),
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
    if (fault_type and not fault_hits) or "inconclusive" in verdicts:
        verdict = "inconclusive"
    elif "failed" in verdicts:
        verdict = "failed"
    return ExecutionEvidence(
        verdict=verdict,
        fault_type=fault_type,
        fixture_reachable_after_fault=True if fault_type else None,
        fault_hits=fault_hits,
        response_count=response_count,
        response_timeouts=timeouts,
        connection_errors=connection_errors,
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
    with tracer.start_as_current_span(
        "crashlab.run",
        attributes={"crashlab.run.id": str(lease.run_id)},
        record_exception=False,
        set_status_on_exception=False,
    ) as span:
        status, evidence = await supervise_run(lease)
        span.set_attribute("crashlab.run.status", status)
        span.set_attribute("crashlab.run.verdict", evidence.verdict)
        return status, evidence


async def supervise_run(lease: Lease) -> tuple[str, ExecutionEvidence]:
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
            with suppress(asyncio.CancelledError):
                await task


async def serve() -> None:
    while True:
        try:
            lease = await asyncio.to_thread(claim_next)
            if lease is not None:
                try:
                    status, evidence = await run_until_cancelled(lease)
                except ProxyCleanupError:
                    logger.warning(
                        "Run %s could not verify TCP proxy cleanup", lease.run_id
                    )
                    await asyncio.to_thread(
                        finish_run,
                        lease,
                        "error",
                        ExecutionEvidence(cleanup_failed=True),
                    )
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
