"""Fixed-origin, text-only provider adapters. No fallback or retry."""
from dataclasses import dataclass
import httpx
from fastapi import HTTPException

@dataclass(frozen=True)
class Adapter:
    origin: str
    token_field: str

    def request(self, method, path, key, timeout, payload=None):
        try:
            with httpx.Client(timeout=httpx.Timeout(timeout,connect=5),follow_redirects=False,trust_env=False) as client:
                response=client.request(method,self.origin+path,headers={"Authorization":"Bearer "+key},json=payload)
            if response.status_code in (401,403):
                raise HTTPException(422,"Provider rejected credential")
            if response.status_code==429:
                raise HTTPException(429,"Provider rate limit reached")
            if response.status_code==400:
                raise HTTPException(422,"Provider rejected model or request settings")
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError,ValueError,TypeError):
            raise HTTPException(502,"Provider request failed") from None

    def models(self,key):
        try:
            body=self.request("GET","/models",key,10)
            return sorted({m["id"] for m in body["data"] if isinstance(m.get("id"),str)})[:200]
        except (KeyError,TypeError,AttributeError):
            raise HTTPException(502,"Invalid provider response") from None

    def complete(self,key,model,instructions,message,max_tokens,temperature,timeout):
        body=self.request("POST","/chat/completions",key,timeout,{
            "model":model,"messages":[{"role":"system","content":instructions},{"role":"user","content":message}],
            self.token_field:max_tokens,"temperature":temperature,"stream":False})
        try:
            content=body["choices"][0]["message"]["content"]
            if not isinstance(content,str):
                raise ValueError()
            tokens=(body.get("usage") or {}).get("total_tokens")
            return content,tokens if type(tokens) is int and 0<=tokens<=2147483647 else None
        except (ValueError,KeyError,IndexError,TypeError,AttributeError):
            raise HTTPException(502,"Invalid provider response") from None

ADAPTERS={
    "groq":Adapter("https://api.groq.com/openai/v1","max_completion_tokens"),
    "gemini":Adapter("https://generativelanguage.googleapis.com/v1beta/openai","max_tokens"),
    "openai":Adapter("https://api.openai.com/v1","max_completion_tokens"),
}
def adapter(provider):
    if provider not in ADAPTERS:
        raise HTTPException(422,"Unsupported provider")
    return ADAPTERS[provider]
