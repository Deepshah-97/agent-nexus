import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.main import app
from app.core.auth import current_user
from app.core.db import session
from app.models import AgentVersion

@pytest.fixture
def registry():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("PostgreSQL test database required")
    engine = create_engine(url)
    from sqlalchemy import text
    with engine.begin() as connection:
        connection.execute(text('TRUNCATE nexus_workspaces, nexus_service_policies, nexus_policy_audit, nexus_global_policy, nexus_governance_audit, nexus_suspended_users, nexus_admin_grants, nexus_admin_grant_audit CASCADE'))
    first, second = uuid4(), uuid4()
    identity = [first]
    def db():
        with Session(engine) as s:
            yield s
    app.dependency_overrides[session] = db
    app.dependency_overrides[current_user] = lambda: identity[0]
    try:
        yield TestClient(app), identity, first, second, engine
    finally:
        app.dependency_overrides.clear()
        engine.dispose()

def test_registry_isolation_and_versions(registry):
    client, identity, first, second, engine = registry
    w = client.post("/v1/workspaces", json={"name":"Owner workspace"}).json()["id"]
    path = f"/v1/workspaces/{w}/agents"
    payload = {"name":"Example", "service":"website-intelligence"}
    r = client.post(path, json=payload)
    assert r.status_code == 201
    a = r.json()["id"]
    item = f"{path}/{a}"
    assert client.patch(item, json={**payload, "name":"Updated", "expected_version":1}).json()["version"] == 2
    assert client.patch(item, json={**payload, "expected_version":1}).status_code == 409
    with Session(engine) as db:
        assert db.query(AgentVersion).filter_by(agent_id=__import__("uuid").UUID(a)).count() == 2
    identity[0] = second
    assert client.get("/v1/workspaces").json() == []
    assert client.get(path).status_code == 404
    assert client.get(item).status_code == 404
    assert client.post(path, json=payload).status_code == 404
    assert client.patch(item, json={**payload, "expected_version":2}).status_code == 404
    assert client.delete(item).status_code == 404
    other = client.post("/v1/workspaces", json={"name":"Other"}).json()["id"]
    assert client.get(f"/v1/workspaces/{other}/agents/{a}").status_code == 404
    identity[0] = first
    assert client.delete(item).status_code == 204
    assert client.get(item).status_code == 404

def test_auth_required():
    assert TestClient(app).get("/v1/workspaces").status_code == 401
