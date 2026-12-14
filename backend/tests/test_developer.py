from hashlib import sha256
from uuid import UUID
from pydantic import SecretStr
from cryptography.fernet import Fernet
from sqlalchemy.orm import Session
from app.models import PlatformKey
from app.core.config import get_settings
from test_registry import registry

def test_scoped_keys_and_governance(registry,monkeypatch):
    c,identity,first,second,engine=registry
    s=get_settings()
    monkeypatch.setattr(s,"super_admin_user_id",str(first))
    monkeypatch.setattr(s,"execution_enabled",True)
    monkeypatch.setattr(s,"credential_encryption_key",SecretStr(Fernet.generate_key().decode()))
    assert c.put("/v1/admin/services/json",json={"expected_version":0,"policy":{"enabled":True,"model":"mock"}}).status_code==200
    w=c.post("/v1/workspaces",json={"name":"Developer"}).json()["id"]
    root="/v1/workspaces/"+w
    a=c.post(root+"/agents",json={"name":"Agent","service":"json"}).json()["id"]
    assert c.put(root+"/providers/groq",json={"api_key":"fake-test-only-secret"}).status_code==200
    r=c.post(root+"/keys",json={"name":"Integration","agent_id":a})
    assert r.status_code==201
    key=r.json()
    with Session(engine) as db:
        assert db.get(PlatformKey,UUID(key["id"])).digest==sha256(key["key"].encode()).hexdigest()
    assert key["key"] not in c.get(root+"/keys").text
    path="/v1/agents/"+a+"/query"
    headers={"Authorization":"Bearer "+key["key"]}
    assert c.post(path,json={"message":"test"},headers=headers).status_code==503
    assert c.put("/v1/admin/global-policy",json={"expected_version":0,"policy":{"developer_api_allowed":True}}).status_code==200
    monkeypatch.setattr("app.adapters.Adapter.complete",lambda self,*args:("result",8))
    assert c.post(path,json={"message":"test"},headers=headers).json()["output"]=="result"
    from uuid import uuid4
    assert c.post("/v1/agents/"+str(uuid4())+"/query",json={"message":"test"},headers=headers).status_code==401
    rotated=c.post(root+"/keys/"+key["id"]+"/rotate").json()
    assert c.post(path,json={"message":"test"},headers=headers).status_code==401
    headers={"Authorization":"Bearer "+rotated["key"]}
    identity[0]=second
    assert c.get(root+"/keys").status_code==404
    identity[0]=first
    assert c.put("/v1/admin/global-policy",json={"expected_version":1,"policy":{"execution_allowed":False}}).status_code==200
    assert c.post(path,json={"message":"test"},headers=headers).status_code==503
    assert c.delete(root+"/keys/"+rotated["id"]).status_code==204
    assert c.post(path,json={"message":"test"},headers=headers).status_code==401
