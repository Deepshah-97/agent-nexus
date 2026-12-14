from functools import lru_cache
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import get_settings

@lru_cache
def engine():
    url = get_settings().database_url
    if not url.startswith("postgresql+psycopg://"):
        raise HTTPException(503, "Database not configured")
    return create_engine(url, pool_pre_ping=True, pool_size=3, max_overflow=2,
                         hide_parameters=True, connect_args={"connect_timeout": 5})

def session():
    with Session(engine()) as db:
        yield db
