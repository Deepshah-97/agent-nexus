from uuid import UUID, uuid4
from cryptography.fernet import Fernet
from pydantic import SecretStr
from sqlalchemy.orm import Session
from fastapi import HTTPException
import pytest
from app.core.config import get_settings
from app.providers import seal, unseal
from app.models import ProviderConnection, Membership
from test_registry import registry

def test_cipher_binding(monkeypatch):
    monkeypatch.setattr(get_settings(), "credential_encryption_key", SecretStr(Fernet.generate_key().decode()))
    w = uuid4()
    secret = "test-only-secret"
    encrypted = seal(w, "groq", secret)
    assert secret not in encrypted
    assert unseal(w, "groq", encrypted) == secret
    with pytest.raises(HTTPException):
        unseal(uuid4(), "groq", encrypted)
    with pytest.raises(HTTPException):
        unseal(w, "other", encrypted)

def test_provider_lifecycle(registry, monkeypatch):
    client, identity, first, second, engine = registry
    monkeypatch.setattr(get_settings(), "credential_encryption_key", SecretStr(Fernet.generate_key().decode()))
    w = client.post("/v1/workspaces", json={"name":"Vault workspace"}).json()["id"]
    path = f"/v1/workspaces/{w}/providers/groq"
    secret = "fake-test-key-not-real"
    response = client.put(path, json={"api_key":secret})
    assert response.status_code == 200 and secret not in response.text
    assert response.json()["verified"] is False
    with Session(engine) as db:
        row = db.get(ProviderConnection, (UUID(w), "groq"))
        assert secret not in row.ciphertext
        assert unseal(UUID(w), "groq", row.ciphertext) == secret
        db.add(Membership(workspace_id=UUID(w), user_id=second, role="viewer"))
        db.commit()
    def fake_models(key):
        assert key == secret
        return ["mock-model"]
    monkeypatch.setattr("app.adapters.Adapter.models", lambda self,key: fake_models(key))
    assert client.post(path+"/test").json()["models"] == ["mock-model"]
    identity[0] = second
    assert client.get(path).status_code == 403
    assert client.put(path, json={"api_key":secret}).status_code == 403
    assert client.post(path+"/test").status_code == 403
    assert client.delete(path).status_code == 403
    identity[0] = uuid4()
    assert client.get(path).status_code == 404
    identity[0] = first
    bad = client.put(path, json={"api_key":"sensitive bad value"})
    assert bad.status_code == 422 and "sensitive bad value" not in bad.text
    assert client.delete(path).status_code == 204
    assert client.get(path).json()["stored"] is False
