import json
from typing import Any

import pytest

from app.config import Settings
from app.models.schemas import Assessment, Question
from app.services import llm_service as llm_module
from app.services.llm_service import LLMService, LLMServiceError


class FakeResponse:
    def __init__(self, text: str | None) -> None:
        self.text = text


class FakeModels:
    def __init__(self, responses: list[Any]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    async def generate_content(self, **kwargs: Any) -> FakeResponse:
        self.calls.append(kwargs)
        item = self._responses.pop(0) if self._responses else FakeResponse("")
        if isinstance(item, Exception):
            raise item
        return item


class FakeClient:
    def __init__(self, responses: list[Any]) -> None:
        self.models = FakeModels(responses)
        self.aio = self


def build_service(responses: list[Any] | None = None, **settings_kwargs) -> LLMService:
    """LLMService in live mode, with Gemini replaced by a scripted fake client."""
    settings = Settings(gemini_api_key="test-key", **settings_kwargs)
    service = LLMService(settings=settings)
    service._client = FakeClient(responses or [])
    return service


def questions_payload(count: int) -> str:
    return json.dumps(
        {
            "questions": [
                {
                    "id": i + 1,
                    "text": f"Question {i}",
                    "options": ["a", "b", "c", "d"],
                    "correctAnswer": i % 4,
                    "explanation": f"Because {i}",
                }
                for i in range(count)
            ]
        }
    )


ASSESSMENT_PAYLOAD = json.dumps(
    {
        "summary": "Good run.",
        "strengths": ["Recursion", "Complexity analysis"],
        "areasToImprove": ["Graphs"],
        "recommendation": "Practice graph traversals.",
    }
)


def test_mock_mode_does_not_create_client(monkeypatch):
    def boom(**_: Any) -> None:
        raise AssertionError("Gemini client must not be built without an API key")

    monkeypatch.setattr(llm_module.genai, "Client", boom)
    service = LLMService(settings=Settings())
    assert service._client is None


def test_live_mode_creates_client_with_resolved_key(monkeypatch):
    captured: dict[str, Any] = {}

    def fake_client(**kwargs: Any) -> str:
        captured.update(kwargs)
        return "client"

    monkeypatch.setattr(llm_module.genai, "Client", fake_client)
    service = LLMService(settings=Settings(llm_api_key="alias-key"))
    assert captured == {"api_key": "alias-key"}
    assert service._client == "client"


async def test_generate_questions_uses_mock_bank_without_key():
    service = LLMService(settings=Settings())
    questions = await service.generate_questions("DSA", "easy", 5)
    assert len(questions) == 5
    assert all(isinstance(q, Question) for q in questions)


async def test_generate_questions_parses_gemini_payload():
    service = build_service([FakeResponse(questions_payload(2))])
    questions = await service.generate_questions("DSA", "medium", 2)
    assert [q.id for q in questions] == [1, 2]
    assert questions[0].text == "Question 0"
    call = service._client.models.calls[0]
    assert call["model"] == "gemini-2.0-flash"
    assert "Topic: DSA" in call["contents"]


async def test_generate_questions_retries_once_then_succeeds():
    service = build_service(
        [FakeResponse("not json"), FakeResponse(questions_payload(1))]
    )
    questions = await service.generate_questions("SQL", "hard", 1)
    assert len(questions) == 1
    assert len(service._client.models.calls) == 2


async def test_generate_questions_raises_after_two_failures():
    service = build_service([FakeResponse("nope"), FakeResponse("nope")])
    with pytest.raises(LLMServiceError):
        await service.generate_questions("SQL", "hard", 1)
    assert len(service._client.models.calls) == 2


async def test_generate_rejects_empty_response():
    service = build_service([FakeResponse(None)])
    with pytest.raises(ValueError, match="Empty Gemini response"):
        await service._generate(prompt="p", temperature=0.1, json_mode=False)


async def test_generate_sets_json_mime_type():
    service = build_service([FakeResponse("{}")])
    await service._generate(prompt="p", temperature=0.1, json_mode=True)
    config = service._client.models.calls[0]["config"]
    assert config.response_mime_type == "application/json"
    assert config.temperature == 0.1


@pytest.mark.parametrize(
    "raw",
    [
        {"questions": "not-a-list"},
        {"questions": [{}, {}]},
        {"questions": ["not-a-dict"]},
        {"questions": [{"text": "", "options": ["a", "b", "c", "d"], "correctAnswer": 0, "explanation": "e"}]},
        {"questions": [{"text": "t", "options": ["a", "b", "c", "d"], "correctAnswer": 0, "explanation": ""}]},
        {"questions": [{"text": "t", "options": ["a", "b", "c"], "correctAnswer": 0, "explanation": "e"}]},
        {"questions": [{"text": "t", "options": ["a", " ", "c", "d"], "correctAnswer": 0, "explanation": "e"}]},
        {"questions": [{"text": "t", "options": ["a", "b", "c", "d"], "correctAnswer": 9, "explanation": "e"}]},
        {"questions": [{"text": "t", "options": ["a", "b", "c", "d"], "correctAnswer": None, "explanation": "e"}]},
        {"questions": [{"text": "t", "options": ["a", "b", "c", "d"], "correctAnswer": 1.5, "explanation": "e"}]},
    ],
)
def test_validate_questions_rejects_malformed_payloads(raw):
    service = build_service()
    with pytest.raises(ValueError):
        service._validate_questions(raw, "DSA", "easy", 1)


def test_validate_questions_rejects_duplicate_texts():
    service = build_service()
    item = {
        "text": "Same question",
        "options": ["a", "b", "c", "d"],
        "correctAnswer": 0,
        "explanation": "e",
    }
    with pytest.raises(ValueError, match="Duplicate question"):
        service._validate_questions({"questions": [item, dict(item)]}, "DSA", "easy", 2)


@pytest.mark.parametrize("correct", ["2", 2.0, 2])
def test_validate_questions_coerces_index_types(correct):
    service = build_service()
    raw = {
        "questions": [
            {
                "text": " Trimmed text ",
                "options": [" a ", "b", "c", "d"],
                "correctAnswer": correct,
                "explanation": " why ",
            }
        ]
    }
    [q] = service._validate_questions(raw, "DSA", "easy", 1)
    assert q.correctAnswer == 2
    assert q.text == "Trimmed text"
    assert q.options[0] == "a"
    assert q.explanation == "why"


async def test_feedback_falls_back_to_explanation_in_mock_mode(question):
    service = LLMService(settings=Settings())
    correct = await service.evaluate_answer_feedback(
        question=question, selected_answer=1, is_correct=True
    )
    incorrect = await service.evaluate_answer_feedback(
        question=question, selected_answer=0, is_correct=False
    )
    assert correct == f"Correct. {question.explanation}"
    assert incorrect == f"Incorrect. {question.explanation}"


@pytest.mark.parametrize("is_correct,expected", [(True, "Correct."), (False, "Incorrect.")])
async def test_feedback_without_explanation(is_correct, expected):
    service = LLMService(settings=Settings())
    question = Question(
        id=1, text="t", options=["a", "b", "c", "d"], correctAnswer=0, explanation=""
    )
    feedback = await service.evaluate_answer_feedback(
        question=question, selected_answer=0, is_correct=is_correct
    )
    assert feedback == expected


async def test_feedback_uses_gemini_text(question):
    service = build_service([FakeResponse("  Nice work on the halving insight.  ")])
    feedback = await service.evaluate_answer_feedback(
        question=question, selected_answer=1, is_correct=True
    )
    assert feedback == "Nice work on the halving insight."


async def test_feedback_falls_back_when_gemini_fails(question):
    service = build_service([RuntimeError("gemini down")])
    feedback = await service.evaluate_answer_feedback(
        question=question, selected_answer=1, is_correct=True
    )
    assert feedback == f"Correct. {question.explanation}"


async def test_feedback_is_truncated(question):
    service = build_service([FakeResponse("x" * 400)])
    feedback = await service.evaluate_answer_feedback(
        question=question, selected_answer=1, is_correct=True
    )
    assert len(feedback) == 280


async def test_final_assessment_parses_gemini_payload():
    service = build_service([FakeResponse(ASSESSMENT_PAYLOAD)])
    assessment = await service.generate_final_assessment(
        topic="DSA",
        difficulty="medium",
        score=4,
        total=5,
        answer_summaries=[{"questionId": 1, "text": "q", "correct": True}],
    )
    assert assessment.summary == "Good run."
    assert assessment.strengths == ["Recursion", "Complexity analysis"]
    assert assessment.recommendation == "Practice graph traversals."


async def test_final_assessment_retries_then_falls_back_to_mock():
    service = build_service([FakeResponse("broken"), FakeResponse("broken")])
    assessment = await service.generate_final_assessment(
        topic="DSA", difficulty="medium", score=5, total=5, answer_summaries=[]
    )
    assert isinstance(assessment, Assessment)
    assert "100%" in assessment.summary
    assert len(service._client.models.calls) == 2


async def test_final_assessment_uses_mock_without_key():
    service = LLMService(settings=Settings())
    assessment = await service.generate_final_assessment(
        topic="SQL", difficulty="easy", score=0, total=0, answer_summaries=[]
    )
    assert "0%" in assessment.summary


@pytest.mark.parametrize(
    "raw",
    [
        {"summary": "", "strengths": ["s"], "areasToImprove": ["a"], "recommendation": "r"},
        {"summary": "s", "strengths": ["s"], "areasToImprove": ["a"], "recommendation": ""},
        {"summary": "s", "strengths": [], "areasToImprove": ["a"], "recommendation": "r"},
        {"summary": "s", "strengths": "s", "areasToImprove": ["a"], "recommendation": "r"},
        {"summary": "s", "strengths": ["s"], "areasToImprove": [], "recommendation": "r"},
        {"summary": "s", "strengths": ["s"], "areasToImprove": None, "recommendation": "r"},
    ],
)
def test_validate_assessment_rejects_malformed_payloads(raw):
    service = build_service()
    with pytest.raises(ValueError):
        service._validate_assessment(raw)


def test_validate_assessment_trims_and_drops_blank_entries():
    service = build_service()
    assessment = service._validate_assessment(
        {
            "summary": " summary ",
            "strengths": [" recursion ", "  "],
            "areasToImprove": [" graphs ", ""],
            "recommendation": " study ",
        }
    )
    assert assessment.summary == "summary"
    assert assessment.strengths == ["recursion"]
    assert assessment.areasToImprove == ["graphs"]
    assert assessment.recommendation == "study"


@pytest.mark.parametrize(
    "score,total,expected",
    [(5, 5, "Strong performance"), (3, 5, "Solid foundation"), (1, 5, "Early-stage progress")],
)
def test_mock_assessment_tiers(score, total, expected):
    service = build_service()
    percentage = round((score / total) * 100)
    assessment = service._mock_assessment("DSA", score, total, percentage)
    assert expected in assessment.summary
    assert assessment.strengths
    assert assessment.areasToImprove
    assert assessment.recommendation


def test_module_singleton_defaults_to_mock_mode():
    assert isinstance(llm_module.llm_service, LLMService)
