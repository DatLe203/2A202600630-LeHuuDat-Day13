from fastapi.testclient import TestClient
from app.main import app


def test_logs_html_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/logs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Log Pipeline" in response.text


def test_api_logs_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/api/logs")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
