from uuid import uuid4
from cryptography.fernet import Fernet
from pydantic import SecretStr
from app.core.config import get_settings
from test_registry import registry

def test_execution_limits_and_isolation(registry, monkeypatch):
    client, identity, first, second, engine = registry
    settings = get_settings()
    monkeypatch.setattr(settings, "credential_encryption_key", SecretStr(Fernet.generate_key().decode()))
    monkeypatch.setattr(settings, "execution_enabled", False)
    monkeypatch.setattr(settings, "super_admin_user_id", str(first))
    assert client.put("/v1/admin/services/website", json={"expected_version":0,"policy":{"enabled":True,"model":"mock-model","max_tokens":128}}).status_code == 200
    w = client.post("/v1/workspaces", json={"name":"Execution test"}).json()["id"]
    root = f"/v1/workspaces/{w}"
    a = client.post(root+"/agents", json={"name":"Test", "service":"website-intelligence",
        "configuration":{"model":"mock-model"}}).json()["id"]
    path = root+f"/agents/{a}/playground"
    assert client.post(path,json={"message":"hello"}).status_code == 503
    monkeypatch.setattr(settings, "execution_enabled", True)
    assert client.post(path,json={"message":"hello"}).status_code == 409
    assert client.put(root+"/providers/groq",json={"api_key":"fake-test-key-only"}).status_code == 200
    def fake(key,model,instructions,message,max_tokens,temperature,timeout):
        assert max_tokens == 128
        assert key == "fake-test-key-only" and model == "mock-model"
        return "mock reply", 17
    monkeypatch.setattr("app.adapters.Adapter.complete",lambda self,*args:fake(*args))
    for _ in range(5):
        response = client.post(path,json={"message":"private prompt"})
        assert response.status_code == 200
        assert response.json()["total_tokens"] == 17
    assert client.post(path,json={"message":"hello"}).status_code == 429
    history = client.get(root+"/executions")
    assert len(history.json()) == 5
    assert "private prompt" not in history.text and "mock reply" not in history.text
    identity[0] = second
    assert client.get(root+"/executions").status_code == 404
    assert client.post(path,json={"message":"hello"}).status_code == 404
