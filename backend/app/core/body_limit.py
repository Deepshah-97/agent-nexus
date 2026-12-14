"""Bound request buffering before request parsing, including chunked requests."""
from starlette.responses import JSONResponse

class BodyLimit:
    def __init__(self,app,max_bytes=131072):
        self.app=app
        self.max_bytes=max_bytes
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http" or scope["method"] not in ("POST","PUT","PATCH","DELETE"):
            return await self.app(scope,receive,send)
        length=next((v for k,v in scope.get("headers",[]) if k==b"content-length"),None)
        if length is not None:
            try:
                if int(length)>self.max_bytes:
                    return await JSONResponse({"detail":"Request too large"},status_code=413)(scope,receive,send)
            except ValueError:
                return await JSONResponse({"detail":"Invalid request"},status_code=400)(scope,receive,send)
        body=bytearray()
        while True:
            event=await receive()
            if event["type"]=="http.disconnect": return
            body.extend(event.get("body",b""))
            if len(body)>self.max_bytes:
                return await JSONResponse({"detail":"Request too large"},status_code=413)(scope,receive,send)
            if not event.get("more_body",False): break
        delivered=False
        async def replay():
            nonlocal delivered
            if not delivered:
                delivered=True
                return {"type":"http.request","body":bytes(body),"more_body":False}
            return await receive()
        return await self.app(scope,replay,send)
