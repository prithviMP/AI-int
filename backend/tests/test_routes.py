import pytest
from fastapi.testclient import TestClient

from app.api import routes
from app.main import app
from app.models.schemas import Assessment, Interview, Question
from app.services.llm_service import LLMServiceError
from app.services.mock_bank import build_mock_questions
from app.store.memory import InMemoryStore


class StubLLM:
    """Deterministic stand-in for the Gemini-backed service."""

    def __init__(self) -> None:
        self.questions_error: Exception | None = None
        self.assessment_calls: list[dict] = []

    async def generate_questions(self, topic, difficulty, number_of_questions):
        if self.questions_error is not None:
            raise self.questions_error
        return build_mock_questions(number_of_questions)

    async def evaluate_answer_feedback(self, *, question, selected_answer, is_correct):
        return "correct-feedback" if is_correct else "incorrect-feedback"

    async def generate_final_assessment(self, **kwargs):
        self.assessment_calls.append(kwargs)
        return Assessment(
            summary="summary",
            strengths=["s"],
            areasToImprove=["a"],
            recommendation="r",
        )


@pytest.fixture
def llm(monkeypatch) -> StubLLM:
    stub = StubLLM()
    monkeypatch.setattr(routes, "llm_service", stub)
    return stub


@pytest.fixture
def store(monkeypatch) -> InMemoryStore:
    fresh = InMemoryStore()
    monkeypatch.setattr(routes, "store", fresh)
    return fresh


@pytest.fixture
def client(llm, store) -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def start_interview(client: TestClient, count: int = 5) -> dict:
    response = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": count},
    )
    assert response.status_code == 200
    return response.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_start_returns_first_question_without_answer_key(client, store):
    body = start_interview(client)
    assert body["questionNumber"] == 1
    assert body["totalQuestions"] == 5
    assert set(body["question"]) == {"id", "text", "options"}
    assert store.get(body["interviewId"]) is not None


def test_start_rejects_invalid_payload(client):
    response = client.post(
        "/api/interview/start",
        json={"topic": "Cooking", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert response.status_code == 422


def test_start_maps_llm_error_to_502(client, llm):
    llm.questions_error = LLMServiceError("gemini unavailable")
    response = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert response.status_code == 502
    assert response.json()["detail"] == "gemini unavailable"


def test_start_maps_unexpected_error_to_500(client, llm):
    llm.questions_error = RuntimeError("boom")
    response = client.post(
        "/api/interview/start",
        json={"topic": "DSA", "difficulty": "easy", "numberOfQuestions": 5},
    )
    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to start interview"


def test_answer_returns_next_question_and_scores_correct(client, store):
    started = start_interview(client)
    interview_id = started["interviewId"]
    correct = store.get(interview_id).questions[0].correctAnswer

    response = client.post(
        f"/api/interview/{interview_id}/answer",
        json={"questionId": started["question"]["id"], "answer": correct},
    )
    body = response.json()
    assert response.status_code == 200
    assert body["correct"] is True
    assert body["score"] == 1
    assert body["feedback"] == "correct-feedback"
    assert body["completed"] is False
    assert body["questionNumber"] == 2
    assert body["totalQuestions"] == 5
    assert set(body["nextQuestion"]) == {"id", "text", "options"}
    assert store.get(interview_id).score == 1


def test_answer_marks_incorrect_without_scoring(client, store):
    started = start_interview(client)
    interview_id = started["interviewId"]
    correct = store.get(interview_id).questions[0].correctAnswer

    response = client.post(
        f"/api/interview/{interview_id}/answer",
        json={"questionId": started["question"]["id"], "answer": (correct + 1) % 4},
    )
    body = response.json()
    assert body["correct"] is False
    assert body["score"] == 0
    assert body["feedback"] == "incorrect-feedback"
    assert store.get(interview_id).score == 0


def test_answer_unknown_interview_returns_404(client):
    response = client.post(
        "/api/interview/missing/answer", json={"questionId": 1, "answer": 0}
    )
    assert response.status_code == 404


def test_answer_rejects_mismatched_question_id(client):
    started = start_interview(client)
    response = client.post(
        f"/api/interview/{started['interviewId']}/answer",
        json={"questionId": 99, "answer": 0},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid question"


def test_answer_rejects_out_of_range_option(client):
    started = start_interview(client)
    response = client.post(
        f"/api/interview/{started['interviewId']}/answer",
        json={"questionId": started["question"]["id"], "answer": 7},
    )
    assert response.status_code == 422


def test_answer_on_completed_interview_returns_400(client, store, question):
    interview = Interview(
        id="done",
        topic="DSA",
        difficulty="easy",
        questions=[question],
        status="completed",
    )
    store.create(interview)
    response = client.post(
        "/api/interview/done/answer", json={"questionId": question.id, "answer": 0}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Interview already completed"


def test_answer_without_active_question_returns_400(client, store, question):
    store.create(
        Interview(
            id="drained",
            topic="DSA",
            difficulty="easy",
            questions=[question],
            current_question_index=1,
        )
    )
    response = client.post(
        "/api/interview/drained/answer", json={"questionId": question.id, "answer": 0}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "No active question"


def answer_all(client: TestClient, store: InMemoryStore, interview_id: str) -> None:
    while True:
        interview = store.get(interview_id)
        idx = interview.current_question_index
        if idx >= len(interview.questions):
            return
        current: Question = interview.questions[idx]
        response = client.post(
            f"/api/interview/{interview_id}/answer",
            json={"questionId": current.id, "answer": current.correctAnswer},
        )
        assert response.status_code == 200


def test_last_answer_completes_interview(client, store):
    started = start_interview(client, count=5)
    interview_id = started["interviewId"]
    answer_all(client, store, interview_id)
    interview = store.get(interview_id)
    assert interview.status == "completed"
    assert interview.score == 5


def test_result_returns_score_and_assessment(client, store, llm):
    started = start_interview(client, count=5)
    interview_id = started["interviewId"]
    answer_all(client, store, interview_id)

    response = client.get(f"/api/interview/{interview_id}/result")
    body = response.json()
    assert response.status_code == 200
    assert body["score"] == 5
    assert body["total"] == 5
    assert body["percentage"] == 100
    assert body["topic"] == "DSA"
    assert body["assessment"]["summary"] == "summary"
    assert len(llm.assessment_calls) == 1
    assert llm.assessment_calls[0]["answer_summaries"][0]["correct"] is True


def test_result_is_cached_after_first_request(client, store, llm):
    started = start_interview(client, count=5)
    answer_all(client, store, started["interviewId"])
    client.get(f"/api/interview/{started['interviewId']}/result")
    client.get(f"/api/interview/{started['interviewId']}/result")
    assert len(llm.assessment_calls) == 1


def test_result_unknown_interview_returns_404(client):
    assert client.get("/api/interview/missing/result").status_code == 404


def test_result_before_completion_returns_400(client):
    started = start_interview(client)
    response = client.get(f"/api/interview/{started['interviewId']}/result")
    assert response.status_code == 400
    assert response.json()["detail"] == "Interview not completed"


def test_result_with_no_questions_reports_zero_percent(client, store):
    store.create(
        Interview(
            id="empty",
            topic="SQL",
            difficulty="hard",
            questions=[],
            status="completed",
        )
    )
    body = client.get("/api/interview/empty/result").json()
    assert body["total"] == 0
    assert body["percentage"] == 0


def test_cors_headers_allow_frontend_origin(client):
    response = client.options(
        "/api/interview/start",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_allowed_origins_are_deduplicated():
    from app.main import allow_origins

    assert len(allow_origins) == len(set(allow_origins))
    assert "http://localhost:3000" in allow_origins
