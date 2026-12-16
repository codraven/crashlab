from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/api/v1/health").json() == {"status": "ok"}


def test_valid_schema():
    response = client.post(
        "/api/v1/experiments/validate", json={"name": "checkout", "seed": 42}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "schema_valid"


def test_reject_unsafe_concurrency():
    assert (
        client.post(
            "/api/v1/experiments/validate",
            json={"name": "checkout", "seed": 42, "concurrency": 21},
        ).status_code
        == 422
    )


def test_reject_unknown_fields():
    assert (
        client.post(
            "/api/v1/experiments/validate",
            json={"name": "checkout", "seed": 42, "command": "shell"},
        ).status_code
        == 422
    )


def test_reject_cross_origin_browser_write():
    response = client.post(
        "/api/v1/experiments/validate",
        headers={"Origin": "https://unrelated.example"},
        json={"name": "Checkout", "seed": 0},
    )
    assert response.status_code == 403


def test_allow_same_origin_browser_write():
    response = client.post(
        "/api/v1/experiments/validate",
        headers={"Origin": "http://testserver"},
        json={"name": "Checkout", "seed": 0},
    )
    assert response.status_code == 200


def test_cap_body_bytes_even_without_content_length():
    response = client.post(
        "/api/v1/experiments/validate",
        content=iter([b"x" * 32768, b"y" * 32768, b"z"]),
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 413
