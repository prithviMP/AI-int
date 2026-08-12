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

    @property
    def resolved_api_key(self) -> str:
        return self.gemini_api_key.strip() or self.llm_api_key.strip()

    @property
    def use_mock_llm(self) -> bool:
        return not bool(self.resolved_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
