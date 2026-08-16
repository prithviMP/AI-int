import logging
import uuid

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    AnswerRequest,
    AnswerResponse,
    AnswerRecord,
    Interview,
    InterviewStartRequest,
    ResultResponse,
    StartInterviewResponse,
    to_public_question,
)
from app.services.llm_service import LLMServiceError, llm_service
from app.store.memory import store

logger = logging.getLogger(__name__)

router = APIRouter()


def _persist(interview: Interview) -> None:
    """Write the interview back to the store, surfacing lost-state errors."""
    try:
        store.update(interview)
    except KeyError as exc:
        logger.exception("Interview %s vanished from the store", interview.id)
        raise HTTPException(
            status_code=404, detail="Interview no longer exists"
        ) from exc


@router.post("/interview/start", response_model=StartInterviewResponse)
async def start_interview(body: InterviewStartRequest) -> StartInterviewResponse:
    try:
        questions = await llm_service.generate_questions(
            topic=body.topic,
            difficulty=body.difficulty,
            number_of_questions=body.numberOfQuestions,
        )
    except LLMServiceError as exc:
        logger.exception("LLM failed on start")
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected start failure")
        raise HTTPException(
            status_code=500, detail="Failed to start interview"
        ) from exc

    if not questions:
        logger.error("Question generation returned an empty set")
        raise HTTPException(status_code=502, detail="No questions were generated")

    interview = Interview(
        id=str(uuid.uuid4()),
        topic=body.topic,
        difficulty=body.difficulty,
        questions=questions,
        answers=[],
        current_question_index=0,
        score=0,
        status="in_progress",
    )
    store.create(interview)
    first = questions[0]
    return StartInterviewResponse(
        interviewId=interview.id,
        question=to_public_question(first),
        questionNumber=1,
        totalQuestions=len(questions),
    )


@router.post(
    "/interview/{interview_id}/answer",
    response_model=AnswerResponse,
)
async def submit_answer(
    interview_id: str,
    body: AnswerRequest,
) -> AnswerResponse:
    interview = store.get(interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found")
    if interview.status == "completed":
        raise HTTPException(status_code=400, detail="Interview already completed")

    idx = interview.current_question_index
    if idx >= len(interview.questions):
        raise HTTPException(status_code=400, detail="No active question")

    current = interview.questions[idx]
    if body.questionId != current.id:
        raise HTTPException(status_code=400, detail="Invalid question")
    if body.answer >= len(current.options):
        raise HTTPException(status_code=400, detail="Answer index out of range")

    is_correct = body.answer == current.correctAnswer

    # Generate feedback before mutating the interview: the store holds this same
    # object, so a failure after mutation would leave a half-recorded answer
    # that gets double-counted on retry.
    try:
        feedback = await llm_service.evaluate_answer_feedback(
            question=current,
            selected_answer=body.answer,
            is_correct=is_correct,
        )
    except LLMServiceError as exc:
        logger.exception("Feedback generation failed for interview %s", interview_id)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected answer failure for interview %s", interview_id)
        raise HTTPException(
            status_code=500, detail="Failed to evaluate answer"
        ) from exc

    if is_correct:
        interview.score += 1
    interview.answers.append(
        AnswerRecord(
            questionId=current.id,
            answer=body.answer,
            correct=is_correct,
            feedback=feedback,
        )
    )
    interview.current_question_index += 1

    if interview.current_question_index >= len(interview.questions):
        interview.status = "completed"
        _persist(interview)
        return AnswerResponse(
            correct=is_correct,
            score=1 if is_correct else 0,
            feedback=feedback,
            completed=True,
        )

    _persist(interview)
    next_q = interview.questions[interview.current_question_index]
    return AnswerResponse(
        correct=is_correct,
        score=1 if is_correct else 0,
        feedback=feedback,
        completed=False,
        questionNumber=interview.current_question_index + 1,
        totalQuestions=len(interview.questions),
        nextQuestion=to_public_question(next_q),
    )


@router.get("/interview/{interview_id}/result", response_model=ResultResponse)
async def get_result(interview_id: str) -> ResultResponse:
    interview = store.get(interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found")
    if interview.status != "completed":
        raise HTTPException(status_code=400, detail="Interview not completed")

    total = len(interview.questions)
    percentage = round((interview.score / total) * 100) if total else 0

    if interview.assessment is None:
        summaries = []
        for q in interview.questions:
            ans = next((a for a in interview.answers if a.questionId == q.id), None)
            summaries.append(
                {
                    "questionId": q.id,
                    "text": q.text,
                    "correct": bool(ans.correct) if ans else False,
                }
            )
        try:
            interview.assessment = await llm_service.generate_final_assessment(
                topic=interview.topic,
                difficulty=interview.difficulty,
                score=interview.score,
                total=total,
                answer_summaries=summaries,
            )
        except LLMServiceError as exc:
            logger.exception("Assessment failed for interview %s", interview_id)
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:  # noqa: BLE001
            logger.exception(
                "Unexpected assessment failure for interview %s", interview_id
            )
            raise HTTPException(
                status_code=500, detail="Failed to build assessment"
            ) from exc
        _persist(interview)

    return ResultResponse(
        score=interview.score,
        total=total,
        percentage=percentage,
        topic=interview.topic,
        difficulty=interview.difficulty,
        assessment=interview.assessment,
    )
