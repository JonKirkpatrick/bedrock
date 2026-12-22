from fastapi.testclient import TestClient

from bedrock.backend.app import create_app
from bedrock.config import Settings
from bedrock.identity import ApplicationIdentity


def test_health_endpoint_reports_application_identity():
    identity = ApplicationIdentity(
        name="Test App", app_id="test-app", description="Test",
        package="test_app", executable="test-app",
    )
    app = create_app(Settings(identity=identity))

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "test-app"}


def test_identity_endpoint_reports_authoritative_identity():
    with TestClient(create_app()) as client:
        response = client.get("/api/identity")

    assert response.status_code == 200
    assert response.json() == {
        "name": "Bedrock Example",
        "id": "bedrock-example",
        "description": "A desktop application built from the Bedrock template",
    }


def test_root_serves_frontend_entry_point():
    with TestClient(create_app()) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Your desktop application starts here." in response.text


def test_frontend_assets_are_served():
    with TestClient(create_app()) as client:
        response = client.get("/assets/app.js")

    assert response.status_code == 200
    assert "getIdentity" in response.text
