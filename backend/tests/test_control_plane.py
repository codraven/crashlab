from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.database import get_engine
from app.main import app

BACKEND = Path(__file__).resolve().parents[1]


def test_control_plane_with_migrated_database(monkeypatch, tmp_path):
    monkeypatch.setenv("CRASHLAB_DATABASE_URL", f"sqlite:///{tmp_path / 'control.db'}")
    config = Config(BACKEND / "alembic.ini")
    command.upgrade(config, "head")
    engine = get_engine()
    try:
        command.check(config)
        with TestClient(app) as client:
            project = client.post("/api/v1/projects", json={"name": "Checkout"}).json()
            url = f"/api/v1/projects/{project['id']}"
            experiment = client.post(
                f"{url}/experiments", json={"name": "Check", "seed": 4}
            )
            assert experiment.status_code == 201
            assert client.get(f"{url}/experiments").json() == [experiment.json()]
            contract = {
                "name": "Inventory",
                "rules": [
                    {
                        "name": "stock",
                        "operator": "ge",
                        "observation": "stock",
                        "expected": 0,
                    }
                ],
            }
            assert client.post(f"{url}/contracts", json=contract).status_code == 201
            assert client.get(f"{url}/contracts").json()[0]["document"] == contract
            assert client.get(f"{url}/runs").json() == []
        command.downgrade(config, "base")
        assert inspect(engine).get_table_names() == ["alembic_version"]
    finally:
        engine.dispose()
        get_engine.cache_clear()
