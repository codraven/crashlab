import asyncio
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session

from app import worker
from app.database import get_engine
from app.main import app
from app.records import Run
from app.worker import claim_next, execute, finish_run


def test_checkout_contract():
    snapshot = {
        "experiment": {
            "name": "checkout",
            "seed": 0,
            "fixture": "checkout",
            "concurrency": 20,
        },
        "contract": {
            "name": "Inventory",
            "rules": [
                {
                    "name": "Conservation",
                    "observation": "inventory_accounted",
                    "operator": "eq",
                    "expected": 10,
                },
                {
                    "name": "Order count",
                    "observation": "orders",
                    "operator": "eq",
                    "expected": 10,
                },
            ],
        },
    }
    assert asyncio.run(execute(snapshot)).verdict == "passed"
    snapshot["contract"]["rules"][1]["expected"] = 11
    assert asyncio.run(execute(snapshot)).verdict == "failed"
    snapshot["contract"]["rules"][1]["observation"] = "nonexistent"
    assert asyncio.run(execute(snapshot)).verdict == "inconclusive"


def test_postgresql_queue_and_cancellation(monkeypatch):
    url = os.environ.get("CRASHLAB_TEST_DATABASE_URL")
    if not url:
        pytest.skip(
            "CRASHLAB_TEST_DATABASE_URL must point to a disposable PostgreSQL database"
        )
    monkeypatch.setenv("CRASHLAB_DATABASE_URL", url)
    config = Config(Path(__file__).resolve().parents[1] / "alembic.ini")
    command.upgrade(config, "head")
    try:
        command.check(config)
        with TestClient(app) as client:
            project = client.post(
                "/api/v1/projects", json={"name": "Queue Test"}
            ).json()
            base = f"/api/v1/projects/{project['id']}"
            experiment = client.post(
                f"{base}/experiments",
                json={"name": "Checkout", "seed": 0, "fixture": "checkout"},
            ).json()
            contract = client.post(
                f"{base}/contracts",
                json={
                    "name": "Inventory",
                    "rules": [
                        {
                            "name": "stock",
                            "observation": "stock",
                            "operator": "eq",
                            "expected": 9,
                        }
                    ],
                },
            ).json()
            endpoint = f"{base}/experiments/{experiment['id']}/runs"
            response = client.post(endpoint, json={"contract_id": contract["id"]})
            assert response.status_code == 202
            run = response.json()
            run_url = f"{base}/runs/{run['id']}"
            lease = claim_next()
            assert str(lease.run_id) == run["id"]
            assert claim_next() is None
            assert asyncio.run(execute(lease.snapshot)).verdict == "passed"
            assert client.post(f"{run_url}/cancel").json()["cancel_requested"]
            finish_run(lease, "completed", asyncio.run(execute(lease.snapshot)))
            assert client.get(run_url).json()["status"] == "cancelled"
            stream = client.get(f"{run_url}/events", headers={"Last-Event-ID": "1"})
            assert stream.status_code == 200
            assert "event: queued" not in stream.text
            assert "event: running" in stream.text
            assert "event: finished" in stream.text
            assert client.get(f"{run_url}/evidence").json()["verdict"] == "inconclusive"

            completed = client.post(
                endpoint, json={"contract_id": contract["id"]}
            ).json()
            completed_url = f"{base}/runs/{completed['id']}"
            lease = claim_next()
            evidence = asyncio.run(execute(lease.snapshot))
            finish_run(lease, "completed", evidence)
            assert (
                client.get(f"{completed_url}/evidence").json() == evidence.model_dump()
            )

            capsule = client.get(f"{completed_url}/capsule").json()
            assert capsule["version"] == 1
            assert capsule["experiment"]["name"] == "Checkout replay"
            assert capsule["evidence"] == evidence.model_dump()
            imported = client.post(f"{base}/capsules/import", json=capsule)
            assert imported.status_code == 201
            ids = imported.json()
            replay = client.post(
                f"{base}/experiments/{ids['experiment_id']}/runs",
                json={"contract_id": ids["contract_id"]},
            )
            assert replay.status_code == 202
            lease = claim_next()
            replay_evidence = asyncio.run(execute(lease.snapshot))
            assert replay_evidence == evidence
            finish_run(lease, "completed", replay_evidence)
            assert (
                client.post(
                    f"{base}/capsules/import",
                    content=b"x" * 16385,
                    headers={"Content-Type": "application/json"},
                ).status_code
                == 413
            )
            capsule["experiment"]["faults"] = [
                {"target": "other", "type": "http_error", "duration_ms": 1}
            ]
            assert (
                client.post(f"{base}/capsules/import", json=capsule).status_code == 422
            )

            matrix = {
                "seed": 4,
                "concurrency_levels": [1, 2],
                "faults": ["control", "missing_field"],
                "max_scenarios": 3,
            }
            plan = client.post(f"{base}/explorations/preview", json=matrix)
            assert plan.status_code == 200
            assert len(plan.json()) == 3
            batch = client.post(
                f"{base}/explorations", json={**matrix, "contract_id": contract["id"]}
            )
            assert batch.status_code == 202
            assert len(batch.json()) == 3
            for item in batch.json():
                assert (
                    client.post(f"{base}/runs/{item['id']}/cancel").status_code == 200
                )

            expired = client.post(endpoint, json={"contract_id": contract["id"]}).json()
            expired_url = f"{base}/runs/{expired['id']}"
            lease = claim_next()
            with Session(get_engine()) as db, db.begin():
                db.execute(
                    update(Run)
                    .where(Run.id == lease.run_id)
                    .values(lease_until=datetime.now(UTC) - timedelta(seconds=1))
                )
            assert not worker.lease_is_active(lease)
            finish_run(lease, "completed", evidence)
            assert claim_next() is None
            assert client.get(expired_url).json()["status"] == "error"

            queued = client.post(endpoint, json={"contract_id": contract["id"]}).json()
            queued_url = f"{base}/runs/{queued['id']}"
            assert client.post(f"{queued_url}/cancel").json()["status"] == "cancelled"
            assert claim_next() is None
    finally:
        get_engine().dispose()
        get_engine.cache_clear()
        command.downgrade(config, "base")


def test_active_cancellation_waits_for_fixture_cleanup(monkeypatch):
    cleaned = False

    def lease_is_active(lease):
        return False

    async def execute(snapshot):
        nonlocal cleaned
        try:
            await asyncio.Future()
        finally:
            cleaned = True

    monkeypatch.setattr(worker, "execute", execute)
    monkeypatch.setattr(worker, "lease_is_active", lease_is_active)
    status, evidence = asyncio.run(
        worker.run_until_cancelled(worker.Lease(uuid4(), uuid4(), {}))
    )
    assert status == "cancelled"
    assert evidence.verdict == "inconclusive"
    assert cleaned
