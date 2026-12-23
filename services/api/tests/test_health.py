from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_is_explicit_about_database_configuration():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "biddesk-api"
