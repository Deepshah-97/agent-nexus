import httpx
import pytest
from fastapi import HTTPException
from app.adapters import adapter
from app.admin import Policy,effective_model

@pytest.mark.parametrize("provider,host,field",[
 ("groq","api.groq.com","max_completion_tokens"),
 ("gemini","generativelanguage.googleapis.com","max_tokens"),
 ("openai","api.openai.com","max_completion_tokens")])
def test_wire_contract(monkeypatch,provider,host,field):
    def request(self,method,url,**kwargs):
        assert url.startswith("https://"+host+"/")
        assert kwargs["headers"]["Authorization"]=="Bearer test-secret"
        if method=="GET":
            return httpx.Response(200,json={"data":[{"id":"demo"}]},request=httpx.Request(method,url))
        assert kwargs["json"][field]==123
        assert kwargs["json"]["temperature"]==.4
        return httpx.Response(200,json={"choices":[{"message":{"content":"ok"}}],"usage":{"total_tokens":9}},request=httpx.Request(method,url))
    monkeypatch.setattr(httpx.Client,"request",request)
    assert adapter(provider).models("test-secret")==["demo"]
    assert adapter(provider).complete("test-secret","demo","system","hello",123,.4,10)==("ok",9)

def test_no_fallback(monkeypatch):
    calls=[]
    def request(self,method,url,**kwargs):
        calls.append(url)
        return httpx.Response(429,request=httpx.Request(method,url))
    monkeypatch.setattr(httpx.Client,"request",request)
    with pytest.raises(HTTPException) as err:
        adapter("gemini").complete("secret","demo","","hello",10,.2,10)
    assert err.value.status_code==429 and len(calls)==1
    policy=Policy(enabled=True,provider="gemini",model="new")
    assert effective_model(policy,{"provider":"groq","model":""})==("gemini","new")
    with pytest.raises(HTTPException):
        effective_model(policy,{"provider":"groq","model":"old"})
