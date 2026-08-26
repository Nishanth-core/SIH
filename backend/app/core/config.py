from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SIH AI Skill Intelligence Platform"
    app_version: str = "1.0.0"
    environment: str = "development"

    database_url: str

    jwt_secret: str
    jwt_algorithm: str = "HS256"

    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    cohere_api_key: str | None = None
    cohere_embed_model: str = "embed-english-v3.0"
    cohere_chat_model: str = "command-r-plus"
    upload_dir: str = "uploads"

    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    database_ssl_verify: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def UPLOAD_DIR(self) -> str:
        return self.upload_dir

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def async_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+asyncpg://", 1)
        return url

    @property
    def is_supabase(self) -> bool:
        host = self.async_database_url.lower()
        return "supabase.co" in host or "supabase.com" in host or "pooler.supabase.com" in host


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
