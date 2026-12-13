import time
from uuid import uuid4
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from app.core.auth import verify_token

def test_signed_token_validation():
    key = ec.generate_private_key(ec.SECP256R1())
    issuer = "https://example.supabase.co/auth/v1"
    user = uuid4()
    claims = {"sub":str(user), "iss":issuer, "aud":"authenticated", "role":"authenticated",
              "iat":int(time.time()), "exp":int(time.time())+60}
    def token(changes):
        return jwt.encode({**claims, **changes}, key, algorithm="ES256")
    assert verify_token(token({}), issuer, key.public_key()) == user
    for changes in ({"aud":"wrong"}, {"iss":"https://other"}, {"exp":0}, {"role":"anon"}, {"is_anonymous":True}):
        with pytest.raises((jwt.PyJWTError, ValueError)):
            verify_token(token(changes), issuer, key.public_key())
    with pytest.raises(jwt.PyJWTError):
        verify_token(token({}), issuer, ec.generate_private_key(ec.SECP256R1()).public_key())
