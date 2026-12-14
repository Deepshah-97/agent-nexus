from app.core.config import get_settings
from test_registry import registry

def test_admin_policy(registry,monkeypatch):
    client,identity,first,second,engine=registry
    monkeypatch.setattr(get_settings(),"super_admin_user_id",str(first))
    path="/v1/admin/services/document"
    assert client.get("/v1/admin/session").status_code==200
    r=client.put(path,json={"expected_version":0,"policy":{"model":"test","enabled":True,"rpm":2}})
    assert r.status_code==200
    assert r.json()["version"]==1
    assert client.put(path,json={"expected_version":0,"policy":{}}).status_code==409
    assert client.put(path,json={"expected_version":1,"policy":{"rpm":0}}).status_code==422
    assert any(a["service"]=="document" for a in client.get("/v1/admin/audit").json())
    assert client.put(path,json={"expected_version":1,"policy":{"model":"next","enabled":True}}).status_code==200
    assert client.post(path+"/rollback",json={"expected_version":2,"revision":1}).json()["policy"]["model"]=="test"
    identity[0]=second
    assert client.get("/v1/admin/services").status_code==403
    assert client.put(path,json={"expected_version":1,"policy":{}}).status_code==403
    assert client.get("/v1/admin/audit").status_code==403
    assert client.get("/v1/service-policies").status_code==200
