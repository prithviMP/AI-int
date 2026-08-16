import pytest
from pydantic import ValidationError

from app.models.schemas import (
    AnswerRequest,
    Interview,
    InterviewStartRequest,
    Question,
    to_public_question,
)


def test_to_public_question_omits_correct_answer(question: Question):
    public = to_public_question(question)
    assert public.model_dump() == {
        "id": question.id,
        "text": question.text,
        "options": question.options,
    }
    assert "correctAnswer" not in public.model_dump()
    assert "explanation" not in public.model_dump()


@pytest.mark.parametrize("answer", [-1, 4])
def test_answer_request_rejects_out_of_range_index(answer):
    with pytest.raises(ValidationError):
        AnswerRequest(questionId=1, answer=answer)


@pytest.mark.parametrize("answer", [0, 3])
def test_answer_request_accepts_valid_index(answer):
    assert AnswerRequest(questionId=1, answer=answer).answer == answer


def test_start_request_rejects_unknown_topic():
    with pytest.raises(ValidationError):
        InterviewStartRequest(
            topic="Cooking", difficulty="easy", numberOfQuestions=5
        )


def test_start_request_rejects_unsupported_question_count():
    with pytest.raises(ValidationError):
        InterviewStartRequest(topic="DSA", difficulty="easy", numberOfQuestions=7)


def test_question_rejects_out_of_range_correct_answer():
    with pytest.raises(ValidationError):
        Question(
            id=1, text="t", options=["a", "b", "c", "d"], correctAnswer=4, explanation="e"
        )


def test_interview_defaults(question: Question):
    interview = Interview(
        id="abc", topic="DSA", difficulty="easy", questions=[question]
    )
    assert interview.answers == []
    assert interview.current_question_index == 0
    assert interview.score == 0
    assert interview.status == "in_progress"
    assert interview.assessment is None
