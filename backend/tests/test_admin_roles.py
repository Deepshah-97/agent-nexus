from app.core.config import get_settings
from test_registry import registry

def test_delegation_opt_in_and_revocation(registry,monkeypatch):
    client,identity,first,second,engine=registry
    settings=get_settings()
    monkeypatch.setattr(settings,"super_admin_user_id",str(first))
    monkeypatch.setattr(settings,"admin_delegation_enabled",False)
    path=f"/v1/admin/roles/{second}"
    assert client.put(path,json={"role":"admin"}).status_code==409
    monkeypatch.setattr(settings,"admin_delegation_enabled",True)
    assert client.put(path,json={"role":"analyst"}).status_code==200
    identity[0]=second
    assert client.get("/v1/admin/session").json()["role"]=="analyst"
    assert client.get("/v1/admin/services").status_code==200
    assert client.put("/v1/admin/services/custom",json={"expected_version":0,"policy":{}}).status_code==403
    assert client.get("/v1/admin/roles").status_code==403
    identity[0]=first
    assert client.put(path,json={"role":"admin"}).status_code==200
    identity[0]=second
    assert client.put("/v1/admin/services/custom",json={"expected_version":0,"policy":{}}).status_code==200
    assert client.delete(path).status_code==403
    monkeypatch.setattr(settings,"admin_delegation_enabled",False)
    assert client.get("/v1/admin/services").status_code==403
    monkeypatch.setattr(settings,"admin_delegation_enabled",True)
    identity[0]=first
    assert client.delete(path).status_code==204
    assert len(client.get("/v1/admin/role-audit").json())>=3
    identity[0]=second
    assert client.get("/v1/admin/session").status_code==403
