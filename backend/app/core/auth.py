from functools import lru_cache
from uuid import UUID
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import get_settings
from app.core.db import engine
from app.models import SuspendedUser
from sqlalchemy.orm import Session

bearer = HTTPBearer(auto_error=False)

@lru_cache
def jwks(issuer: str):
    return jwt.PyJWKClient(issuer + "/.well-known/jwks.json", timeout=5)

def verify_token(token: str, issuer: str, key) -> UUID:
    claims = jwt.decode(token, key, algorithms=["ES256", "RS256"],
                        audience="authenticated", issuer=issuer,
                        options={"require": ["exp", "iat", "sub", "aud", "iss"]})
    if claims.get("role") != "authenticated" or claims.get("is_anonymous", False):
        raise ValueError("Not an authenticated user")
    return UUID(claims["sub"])

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> UUID:
    if not credentials:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    url = get_settings().supabase_url.rstrip("/")
    if not url.startswith("https://"):
        raise HTTPException(503, "Authentication not configured")
    issuer = url + "/auth/v1"
    token = credentials.credentials
    try:
        if len(token) > 8192 or jwt.get_unverified_header(token).get("alg") not in ("ES256", "RS256"):
            raise ValueError("Unsupported token")
        key = jwks(issuer).get_signing_key_from_jwt(token).key
        user = verify_token(token, issuer, key)
        with Session(engine()) as db:
            if db.get(SuspendedUser,user):
                raise HTTPException(403,"Account suspended")
        return user
    except (jwt.PyJWTError, ValueError, TypeError, KeyError):
        raise HTTPException(401, "Invalid access token", headers={"WWW-Authenticate": "Bearer"}) from None
