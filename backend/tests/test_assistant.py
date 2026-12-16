import asyncio
import json

import httpx
import pytest
from pydantic import ValidationError

from app.assistant import suggest


def test_local_model_output_is_schema_bound(monkeypatch):
    make_client = httpx.AsyncClient
    proposal = {
        "experiment": {"seed": 8},
        "contract": {
            "rules": [{"observation": "stock", "operator": "ge", "expected": 0}]
        },
    }

    def respond(request):
        assert request.url == httpx.URL("http://127.0.0.1:11434/api/chat")
        assert json.loads(request.content)["stream"] is False
        return httpx.Response(200, json={"message": {"content": json.dumps(proposal)}})

    def client(**options):
        return make_client(transport=httpx.MockTransport(respond), **options)

    monkeypatch.setattr(httpx, "AsyncClient", client)
    result = asyncio.run(suggest("local-example", "Check inventory"))
    assert result.approval_required
    assert result.experiment.seed == 8

    proposal["experiment"]["target_url"] = "https://outside.example"
    with pytest.raises(ValidationError):
        asyncio.run(suggest("local-example", "Check inventory"))


def test_disabled_local_model_cannot_generate(monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import app

    monkeypatch.delenv("CRASHLAB_LOCAL_AI_MODEL", raising=False)
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/projects/00000000-0000-0000-0000-000000000001/assistant/propose",
            json={"objective": "Check inventory"},
        )
    assert response.status_code == 503
