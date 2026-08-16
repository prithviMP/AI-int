import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import Question
from app.services.llm_service import LLMService, LLMServiceError, llm_service
from app.store.memory import store


@pytest.fixture
def client() -> TestClient:
    # raise_server_exceptions=False so unhandled errors go through the app's
    # error handling instead of being re-raised into the test.
    return TestClient(app, raise_server_exceptions=False)


def start_interview(client: TestClient) -> dict:
    res = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert res.status_code == 200
    return res.json()


def test_start_propagates_llm_failure_as_502(client: TestClient, monkeypatch) -> None:
    async def boom(**kwargs):
        raise LLMServiceError("gemini exploded")

    monkeypatch.setattr(llm_service, "generate_questions", boom)
    res = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert res.status_code == 502
    assert "gemini exploded" in res.json()["detail"]


def test_start_rejects_empty_question_set(client: TestClient, monkeypatch) -> None:
    async def empty(**kwargs):
        return []

    monkeypatch.setattr(llm_service, "generate_questions", empty)
    res = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert res.status_code == 502


def test_unexpected_error_returns_json_detail(client: TestClient, monkeypatch) -> None:
    async def boom(**kwargs):
        raise RuntimeError("unexpected")

    monkeypatch.setattr(llm_service, "generate_questions", boom)
    res = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert res.status_code == 500
    assert res.json() == {"detail": "Failed to start interview"}


def test_feedback_failure_does_not_mutate_interview(
    client: TestClient, monkeypatch
) -> None:
    started = start_interview(client)
    interview_id = started["interviewId"]
    interview = store.get(interview_id)
    assert interview is not None
    correct_answer = interview.questions[0].correctAnswer

    async def boom(**kwargs):
        raise LLMServiceError("feedback down")

    monkeypatch.setattr(llm_service, "evaluate_answer_feedback", boom)
    res = client.post(
        f"/api/interview/{interview_id}/answer",
        json={"questionId": started["question"]["id"], "answer": correct_answer},
    )
    assert res.status_code == 502

    # Score and progress must be untouched so a retry is not double-counted.
    assert interview.score == 0
    assert interview.answers == []
    assert interview.current_question_index == 0

    monkeypatch.undo()
    retry = client.post(
        f"/api/interview/{interview_id}/answer",
        json={"questionId": started["question"]["id"], "answer": correct_answer},
    )
    assert retry.status_code == 200
    assert interview.score == 1


def test_answer_out_of_range_is_rejected(client: TestClient) -> None:
    started = start_interview(client)
    res = client.post(
        f"/api/interview/{started['interviewId']}/answer",
        json={"questionId": started["question"]["id"], "answer": 9},
    )
    assert res.status_code == 422  # schema bound (0-3)


def test_lost_interview_on_persist_returns_404(
    client: TestClient, monkeypatch
) -> None:
    started = start_interview(client)
    interview_id = started["interviewId"]

    def vanished(interview):
        raise KeyError(interview.id)

    monkeypatch.setattr(store, "update", vanished)
    res = client.post(
        f"/api/interview/{interview_id}/answer",
        json={"questionId": started["question"]["id"], "answer": 0},
    )
    assert res.status_code == 404
    assert res.json()["detail"] == "Interview no longer exists"


def test_result_propagates_assessment_failure(client: TestClient, monkeypatch) -> None:
    started = start_interview(client)
    interview_id = started["interviewId"]
    question_id = started["question"]["id"]
    completed = False
    while not completed:
        res = client.post(
            f"/api/interview/{interview_id}/answer",
            json={"questionId": question_id, "answer": 0},
        )
        assert res.status_code == 200
        body = res.json()
        completed = body["completed"]
        if not completed:
            question_id = body["nextQuestion"]["id"]

    async def boom(**kwargs):
        raise LLMServiceError("assessment down")

    monkeypatch.setattr(llm_service, "generate_final_assessment", boom)
    res = client.get(f"/api/interview/{interview_id}/result")
    assert res.status_code == 502
    assert "assessment down" in res.json()["detail"]


@pytest.mark.asyncio
async def test_generate_questions_reports_unusable_client(monkeypatch) -> None:
    class BrokenSettings:
        use_mock_llm = False
        resolved_api_key = "key"
        llm_model = "gemini-2.0-flash"

    monkeypatch.setattr(
        "app.services.llm_service.genai.Client",
        lambda **kwargs: (_ for _ in ()).throw(ValueError("bad key")),
    )
    service = LLMService(settings=BrokenSettings())  # type: ignore[arg-type]
    assert service.degraded is True
    with pytest.raises(LLMServiceError) as excinfo:
        await service.generate_questions("DSA", "easy", 5)
    assert "bad key" in str(excinfo.value)


@pytest.mark.asyncio
async def test_feedback_rejects_out_of_range_selection() -> None:
    question = Question(
        id=1,
        text="q",
        options=["a", "b", "c", "d"],
        correctAnswer=0,
        explanation="e",
    )
    with pytest.raises(ValueError):
        await llm_service.evaluate_answer_feedback(
            question=question, selected_answer=7, is_correct=False
        )


def test_health_reports_llm_mode(client: TestClient) -> None:
    body = client.get("/health").json()
    assert body["status"] in {"ok", "degraded"}
