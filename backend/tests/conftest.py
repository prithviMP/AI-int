import pytest

from app.config import Settings, get_settings
from app.models.schemas import Question

_LLM_ENV_VARS = (
    "GEMINI_API_KEY",
    "LLM_API_KEY",
    "LLM_MODEL",
    "FRONTEND_URL",
    "ENVIRONMENT",
)


@pytest.fixture(autouse=True)
def clean_settings(monkeypatch):
    """Keep tests independent from the developer's real environment/.env."""
    for name in _LLM_ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setitem(Settings.model_config, "env_file", None)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def question() -> Question:
    return Question(
        id=1,
        text="What is 2 + 2?",
        options=["3", "4", "5", "6"],
        correctAnswer=1,
        explanation="Basic arithmetic.",
    )
