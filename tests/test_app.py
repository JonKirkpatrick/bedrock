import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

from fastapi.testclient import TestClient

from bedrock.backend.app import create_app
from bedrock.config import Settings
from bedrock.identity import ApplicationIdentity, load_identity


def test_health_endpoint_reports_application_identity():
    identity = ApplicationIdentity(
        name="Test App",
        app_id="test-app",
        description="Test",
        package="test_app",
        distribution="test-distribution",
        executable="test-app",
    )
    app = create_app(Settings(identity=identity))

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "test-app"}


def test_identity_endpoint_reports_authoritative_identity():
    identity = load_identity()

    with TestClient(create_app()) as client:
        response = client.get("/api/identity")

    assert response.status_code == 200
    assert response.json() == {
        "name": identity.name,
        "id": identity.app_id,
        "description": identity.description,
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


def test_application_resources_work_without_repository_layout(tmp_path, monkeypatch):
    repository = Path(__file__).resolve().parents[1]
    package_root = tmp_path / "isolated" / "bedrock"
    shutil.copytree(repository / "src" / "bedrock", package_root)
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(package_root.parent)
    monkeypatch.chdir(tmp_path)

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            dedent(
                """\
                import json
                from fastapi.testclient import TestClient
                from bedrock.backend.app import create_app
                from bedrock.identity import load_identity

                identity = load_identity()
                with TestClient(create_app()) as client:
                    health = client.get('/api/health')
                    frontend = client.get('/')
                print(json.dumps({
                    'identity': identity.app_id,
                    'health': health.json(),
                    'frontend': frontend.text,
                }))
                """
            ),
        ],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert output["identity"] == "bedrock-example"
    assert output["health"] == {"status": "ok", "application": "bedrock-example"}
    assert "Your desktop application starts here." in output["frontend"]
