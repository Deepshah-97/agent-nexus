from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: str = "development"
    execution_enabled: bool = False
    super_admin_user_id: str = ""
    admin_delegation_enabled: bool = False
    database_url: str = ""
    credential_encryption_key: SecretStr = SecretStr("")
    supabase_url: str = ""
    frontend_origin: str = "https://deepshah-97.github.io"
    local_frontend_origin: str = "http://localhost:5173"

@lru_cache
def get_settings() -> Settings:
    return Settings()
