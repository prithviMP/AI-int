from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = ""
    llm_api_key: str = ""  # fallback alias
    llm_model: str = "gemini-2.0-flash"
    frontend_url: str = "http://localhost:3000"
    environment: str = "development"

    # Requests allowed per client IP within rate_limit_window_seconds.
    rate_limit_requests: int = 60
    rate_limit_window_seconds: int = 60
    # Interview retention: cap memory usage of the in-process store.
    interview_ttl_seconds: int = 3600
    max_interviews: int = 1000

    @property
    def resolved_api_key(self) -> str:
        return self.gemini_api_key.strip() or self.llm_api_key.strip()

    @property
    def is_production(self) -> bool:
        return self.environment.strip().lower() == "production"

    @property
    def allowed_origins(self) -> list[str]:
        origins = [
            o.strip().rstrip("/")
            for o in self.frontend_url.split(",")
            if o.strip()
        ]
        if not self.is_production:
            origins += ["http://localhost:3000", "http://127.0.0.1:3000"]
        deduped: list[str] = []
        for origin in origins:
            if origin not in deduped:
                deduped.append(origin)
        return deduped

    @property
    def use_mock_llm(self) -> bool:
        return not bool(self.resolved_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
