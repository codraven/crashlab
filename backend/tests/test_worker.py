import asyncio
import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.database import get_engine
from app.main import app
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
    assert asyncio.run(execute(snapshot)) == "passed"
    snapshot["contract"]["rules"][1]["expected"] = 11
    assert asyncio.run(execute(snapshot)) == "failed"
    snapshot["contract"]["rules"][1]["observation"] = "nonexistent"
    assert asyncio.run(execute(snapshot)) == "inconclusive"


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
            assert asyncio.run(execute(lease.snapshot)) == "passed"
            assert client.post(f"{run_url}/cancel").json()["cancel_requested"]
            finish_run(lease, "completed", "passed")
            assert client.get(run_url).json()["status"] == "cancelled"

            queued = client.post(endpoint, json={"contract_id": contract["id"]}).json()
            queued_url = f"{base}/runs/{queued['id']}"
            assert client.post(f"{queued_url}/cancel").json()["status"] == "cancelled"
            assert claim_next() is None
    finally:
        get_engine().dispose()
        get_engine.cache_clear()
        command.downgrade(config, "base")
