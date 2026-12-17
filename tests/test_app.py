from fastapi.testclient import TestClient

from bedrock.backend.app import create_app
from bedrock.config import Settings


def test_health_endpoint_reports_application_identity():
    app = create_app(Settings(app_name="Test App", app_id="test-app"))

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "test-app"}


def test_root_serves_frontend_entry_point():
    with TestClient(create_app()) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Your desktop application starts here." in response.text


def test_frontend_assets_are_served():
    with TestClient(create_app()) as client:
        response = client.get("/assets/app.js")

    assert response.status_code == 200
    assert "getHealth" in response.text
