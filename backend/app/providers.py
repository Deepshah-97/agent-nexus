"""Server-only provider vault and fixed-origin Groq adapter."""
import json
from uuid import UUID
import httpx
from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException
from app.core.config import get_settings

def cipher():
    try:
        return Fernet(get_settings().credential_encryption_key.get_secret_value().encode())
    except (ValueError, TypeError):
        raise HTTPException(503, "Credential vault not configured") from None

def seal(workspace: UUID, provider: str, secret: str) -> str:
    payload = json.dumps([str(workspace), provider, secret]).encode()
    return cipher().encrypt(payload).decode()

def unseal(workspace: UUID, provider: str, encrypted: str) -> str:
    try:
        w, p, secret = json.loads(cipher().decrypt(encrypted.encode()))
        if w != str(workspace) or p != provider or not isinstance(secret, str):
            raise ValueError()
        return secret
    except (InvalidToken, ValueError, TypeError):
        raise HTTPException(503, "Credential unavailable") from None

def groq_models(secret: str) -> list[str]:
    try:
        with httpx.Client(timeout=10, follow_redirects=False, trust_env=False) as client:
            response = client.get("https://api.groq.com/openai/v1/models",
                                  headers={"Authorization": "Bearer " + secret})
        if response.status_code in (401, 403):
            raise HTTPException(422, "Provider rejected credential")
        if response.status_code == 429:
            raise HTTPException(429, "Provider rate limit reached")
        response.raise_for_status()
        return sorted({m["id"] for m in response.json()["data"]
                       if isinstance(m.get("id"), str)})[:200]
    except (httpx.HTTPError, ValueError, TypeError, KeyError):
        raise HTTPException(502, "Provider unavailable") from None
