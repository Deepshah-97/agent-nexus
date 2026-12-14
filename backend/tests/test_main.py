from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {
        "status": "ok", "service": "agent-nexus", "phase": "2.10"}

def test_no_fake_capabilities():
    data = client.get("/v1/capabilities").json()
    assert data["execution"] == "disabled"
    assert data["authentication"] == "configuration_required"

def test_allowed_cors():
    response = client.options("/health", headers={
        "Origin": "https://deepshah-97.github.io",
        "Access-Control-Request-Method": "GET"})
    assert response.headers["access-control-allow-origin"] == "https://deepshah-97.github.io"

def test_untrusted_cors():
    response = client.options("/health", headers={
        "Origin": "https://untrusted.example",
        "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in response.headers

def test_body_limit():
    assert client.post("/v1/workspaces",content=b"x"*131073).status_code==413
