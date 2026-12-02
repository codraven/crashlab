"""Durable worker for fresh, process-local checkouts."""

import asyncio
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_engine
from app.records import Run
from app.schemas import Contract, Experiment
from app.verification import evaluate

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
    run.lease_token = token
    run.lease_until = now + timedelta(seconds=LEASE_SECONDS)
    return Lease(run.id, token, run.snapshot)


def finish(db: Session, lease: Lease, status: str, verdict: str) -> bool:
    run = db.scalar(
        select(Run)
        .where(
            Run.id == lease.run_id,
            Run.status == "running",
            Run.lease_token == lease.token,
        )
        .with_for_update()
    )
    if run is None:
        return False
    if run.cancel_requested:
        status, verdict = "cancelled", "inconclusive"
    run.status = status
    run.verdict = verdict
    run.lease_token = None
    run.lease_until = None
    return True


async def execute(snapshot: dict) -> str:
    experiment = Experiment.model_validate(snapshot["experiment"])
    contract = Contract.model_validate(snapshot["contract"])
    if experiment.fixture != "checkout" or experiment.faults:
        return "inconclusive"

    # Every run starts with its own inventory and order ledger.
    stock = 10
    orders: set[int] = set()
    lock = asyncio.Lock()

    async def order(number: int) -> None:
        nonlocal stock
        async with lock:
            if stock and number not in orders:
                stock -= 1
                orders.add(number)

    async with asyncio.timeout(experiment.timeout_seconds):
        await asyncio.gather(
            *(order(number) for number in range(experiment.concurrency))
        )
    observations = {
        "stock": stock,
        "orders": len(orders),
        "inventory_accounted": stock + len(orders),
    }
    results = [
        evaluate(observations[rule.observation], rule.expected, rule.operator).verdict
        if rule.observation in observations
        else "inconclusive"
        for rule in contract.rules
    ]
    if "inconclusive" in results:
        return "inconclusive"
    return "failed" if "failed" in results else "passed"


def claim_next() -> Lease | None:
    with Session(get_engine()) as db, db.begin():
        return claim(db)


def finish_run(lease: Lease, status: str, verdict: str) -> None:
    with Session(get_engine()) as db, db.begin():
        finish(db, lease, status, verdict)


async def serve() -> None:
    while True:
        try:
            lease = await asyncio.to_thread(claim_next)
            if lease is not None:
                try:
                    verdict = await execute(lease.snapshot)
                except Exception:  # noqa: BLE001 - contain errors at the worker boundary.
                    logger.warning("Run %s could not complete", lease.run_id)
                    await asyncio.to_thread(finish_run, lease, "error", "inconclusive")
                else:
                    await asyncio.to_thread(finish_run, lease, "completed", verdict)
                continue
        except Exception:  # noqa: BLE001 - contain errors at the worker boundary.
            logger.warning("Worker could not update the execution queue")
        await asyncio.sleep(1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(serve())
