from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get('/api/v1/health').json() == {'status': 'ok'}

def test_valid_schema():
    response = client.post('/api/v1/experiments/validate', json={'name':'checkout','seed':42})
    assert response.status_code == 200
    assert response.json()['status'] == 'schema_valid'

def test_reject_unsafe_concurrency():
    assert client.post('/api/v1/experiments/validate', json={'name':'checkout','seed':42,'concurrency':21}).status_code == 422

def test_reject_unknown_fields():
    assert client.post('/api/v1/experiments/validate', json={'name':'checkout','seed':42,'command':'shell'}).status_code == 422
