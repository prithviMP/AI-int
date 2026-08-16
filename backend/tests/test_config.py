from app.config import Settings, get_settings


def test_defaults_use_mock_llm():
    settings = Settings()
    assert settings.resolved_api_key == ""
    assert settings.use_mock_llm is True
    assert settings.llm_model == "gemini-2.0-flash"
    assert settings.frontend_url == "http://localhost:3000"
    assert settings.environment == "development"


def test_gemini_key_takes_precedence_over_alias():
    settings = Settings(gemini_api_key="primary", llm_api_key="fallback")
    assert settings.resolved_api_key == "primary"
    assert settings.use_mock_llm is False


def test_alias_used_when_gemini_key_blank():
    settings = Settings(gemini_api_key="   ", llm_api_key=" fallback ")
    assert settings.resolved_api_key == "fallback"
    assert settings.use_mock_llm is False


def test_env_vars_are_read(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "from-env")
    monkeypatch.setenv("LLM_MODEL", "gemini-1.5-pro")
    settings = Settings()
    assert settings.resolved_api_key == "from-env"
    assert settings.llm_model == "gemini-1.5-pro"


def test_get_settings_is_cached():
    assert get_settings() is get_settings()
