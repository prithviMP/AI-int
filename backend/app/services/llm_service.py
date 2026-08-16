import json
import logging
from typing import Any

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from app.config import Settings, get_settings
from app.models.schemas import Assessment, Question
from app.services.mock_bank import build_mock_questions

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    pass


# Failures worth a second attempt: malformed/unusable model output and
# transient API errors. Anything else is a bug and must propagate.
RETRYABLE_ERRORS = (
    ValueError,
    TypeError,
    KeyError,
    json.JSONDecodeError,
    genai_errors.APIError,
)


class LLMService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._client: genai.Client | None = None
        self.client_error: str | None = None
        if not self.settings.use_mock_llm:
            try:
                self._client = genai.Client(api_key=self.settings.resolved_api_key)
            except Exception as exc:  # noqa: BLE001
                # Never fail import: record the reason so requests can report it
                # instead of silently degrading to the mock bank.
                self.client_error = f"{type(exc).__name__}: {exc}"
                logger.exception("Gemini client initialisation failed")

    @property
    def degraded(self) -> bool:
        """True when a Gemini key is configured but the client is unusable."""
        return not self.settings.use_mock_llm and self._client is None

    async def generate_questions(
        self,
        topic: str,
        difficulty: str,
        number_of_questions: int,
    ) -> list[Question]:
        if self.settings.use_mock_llm:
            logger.info("Using mock question bank (no GEMINI_API_KEY)")
            return build_mock_questions(number_of_questions)

        if self._client is None:
            raise LLMServiceError(
                "Question service is unavailable: "
                f"{self.client_error or 'Gemini client not initialised'}"
            )

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                raw = await self._request_questions(
                    topic, difficulty, number_of_questions
                )
                return self._validate_questions(
                    raw, topic, difficulty, number_of_questions
                )
            except RETRYABLE_ERRORS as exc:
                last_error = exc
                logger.warning(
                    "Question generation attempt %s failed",
                    attempt + 1,
                    exc_info=exc,
                )

        raise LLMServiceError(
            f"Failed to generate valid questions: {last_error}"
        ) from last_error

    async def evaluate_answer_feedback(
        self,
        *,
        question: Question,
        selected_answer: int,
        is_correct: bool,
    ) -> str:
        if selected_answer < 0 or selected_answer >= len(question.options):
            raise ValueError(
                f"selected_answer {selected_answer} out of range for question "
                f"{question.id} with {len(question.options)} options"
            )

        if is_correct and question.explanation:
            base = f"Correct. {question.explanation}"
        elif not is_correct and question.explanation:
            base = f"Incorrect. {question.explanation}"
        else:
            base = "Correct." if is_correct else "Incorrect."

        if self.settings.use_mock_llm or self._client is None:
            return base[:280]

        try:
            prompt = (
                "Write one short sentence of interview feedback (max 40 words). "
                "Do not reveal other questions. Be direct.\n"
                f"Question: {question.text}\n"
                f"Options: {question.options}\n"
                f"Candidate chose index {selected_answer}: "
                f"{question.options[selected_answer]}\n"
                f"Correct index: {question.correctAnswer}\n"
                f"Result: {'correct' if is_correct else 'incorrect'}\n"
                f"Explanation: {question.explanation}"
            )
            text = await self._chat_text(prompt)
            return (text or base).strip()[:280]
        except RETRYABLE_ERRORS as exc:
            # Feedback is cosmetic: the stored explanation is a faithful
            # fallback, so degrade instead of failing the answer submission.
            logger.warning("Feedback generation failed, using fallback", exc_info=exc)
            return base[:280]

    async def generate_final_assessment(
        self,
        *,
        topic: str,
        difficulty: str,
        score: int,
        total: int,
        answer_summaries: list[dict[str, Any]],
    ) -> Assessment:
        percentage = round((score / total) * 100) if total else 0

        if self.settings.use_mock_llm:
            return self._mock_assessment(topic, score, total, percentage)

        if self._client is None:
            raise LLMServiceError(
                "Assessment service is unavailable: "
                f"{self.client_error or 'Gemini client not initialised'}"
            )

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                raw = await self._request_assessment(
                    topic=topic,
                    difficulty=difficulty,
                    score=score,
                    total=total,
                    percentage=percentage,
                    answer_summaries=answer_summaries,
                )
                return self._validate_assessment(raw)
            except RETRYABLE_ERRORS as exc:
                last_error = exc
                logger.warning(
                    "Assessment attempt %s failed", attempt + 1, exc_info=exc
                )

        logger.error("Assessment failed, falling back to heuristic summary")
        fallback = self._mock_assessment(topic, score, total, percentage)
        # Flag the degradation so callers do not present a canned summary as an
        # AI-generated one.
        return fallback.model_copy(update={"degraded": True})

    async def _generate(
        self,
        *,
        prompt: str,
        temperature: float,
        json_mode: bool,
    ) -> str:
        if self._client is None:
            raise LLMServiceError("Gemini client is not configured")
        config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json" if json_mode else "text/plain",
        )
        response = await self._client.aio.models.generate_content(
            model=self.settings.llm_model,
            contents=prompt,
            config=config,
        )
        text = (response.text or "").strip()
        if not text:
            raise ValueError("Empty Gemini response")
        return text

    async def _request_questions(
        self,
        topic: str,
        difficulty: str,
        number_of_questions: int,
    ) -> dict[str, Any]:
        prompt = (
            "You are an expert technical interviewer.\n"
            "Return ONLY valid JSON matching this schema:\n"
            '{"questions":[{"id":1,"text":"...","options":["a","b","c","d"],'
            '"correctAnswer":0,"explanation":"..."}]}\n'
            "Rules:\n"
            f"- Generate exactly {number_of_questions} distinct MCQs\n"
            f"- Topic: {topic}\n"
            f"- Difficulty: {difficulty}\n"
            "- Exactly 4 options per question\n"
            "- correctAnswer is a 0-based index (0-3)\n"
            "- Explanations must be concise and accurate\n"
            "- Do not include markdown fences\n"
        )
        content = await self._generate(prompt=prompt, temperature=0.4, json_mode=True)
        return json.loads(content)

    async def _request_assessment(
        self,
        *,
        topic: str,
        difficulty: str,
        score: int,
        total: int,
        percentage: int,
        answer_summaries: list[dict[str, Any]],
    ) -> dict[str, Any]:
        payload = {
            "topic": topic,
            "difficulty": difficulty,
            "score": score,
            "total": total,
            "percentage": percentage,
            "answers": answer_summaries,
        }
        prompt = (
            "You are an expert technical interview coach.\n"
            "Return ONLY valid JSON with keys:\n"
            "summary (string, 2-4 sentences with a detailed performance readout),\n"
            "strengths (array of 2-4 specific strings),\n"
            "areasToImprove (array of 2-4 specific strings),\n"
            "recommendation (string, concrete next-step study plan, 2-3 sentences).\n"
            "Be specific to the topic and which answers were correct/incorrect. "
            "Do not invent topics outside the interview. No markdown fences.\n\n"
            f"Performance data:\n{json.dumps(payload, indent=2)}"
        )
        content = await self._generate(prompt=prompt, temperature=0.3, json_mode=True)
        return json.loads(content)

    async def _chat_text(self, prompt: str) -> str:
        return await self._generate(prompt=prompt, temperature=0.2, json_mode=False)

    def _validate_questions(
        self,
        raw: dict[str, Any],
        topic: str,
        difficulty: str,
        number_of_questions: int,
    ) -> list[Question]:
        items = raw.get("questions")
        if not isinstance(items, list) or len(items) != number_of_questions:
            raise ValueError("Invalid question count")

        texts: set[str] = set()
        questions: list[Question] = []
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                raise ValueError("Invalid question item")
            text = str(item.get("text", "")).strip()
            options = item.get("options")
            correct = item.get("correctAnswer")
            explanation = str(item.get("explanation", "")).strip()
            if not text or not explanation:
                raise ValueError("Empty text or explanation")
            if not isinstance(options, list) or len(options) != 4:
                raise ValueError("Need exactly 4 options")
            if any(not str(o).strip() for o in options):
                raise ValueError("Empty option")
            # Gemini sometimes returns floats/strings for indices
            if isinstance(correct, str) and correct.isdigit():
                correct = int(correct)
            if isinstance(correct, float) and correct.is_integer():
                correct = int(correct)
            if not isinstance(correct, int) or correct < 0 or correct > 3:
                raise ValueError("Invalid correctAnswer")
            if text.lower() in texts:
                raise ValueError("Duplicate question")
            texts.add(text.lower())
            questions.append(
                Question(
                    id=i + 1,
                    text=text,
                    options=[str(o).strip() for o in options],
                    correctAnswer=correct,
                    explanation=explanation,
                )
            )
        _ = topic, difficulty
        return questions

    def _validate_assessment(self, raw: dict[str, Any]) -> Assessment:
        summary = str(raw.get("summary", "")).strip()
        strengths = raw.get("strengths")
        areas = raw.get("areasToImprove")
        recommendation = str(raw.get("recommendation", "")).strip()
        if not summary or not recommendation:
            raise ValueError("Missing summary or recommendation")
        if not isinstance(strengths, list) or not strengths:
            raise ValueError("Invalid strengths")
        if not isinstance(areas, list) or not areas:
            raise ValueError("Invalid areasToImprove")
        return Assessment(
            summary=summary,
            strengths=[str(s).strip() for s in strengths if str(s).strip()],
            areasToImprove=[str(a).strip() for a in areas if str(a).strip()],
            recommendation=recommendation,
        )

    def _mock_assessment(
        self,
        topic: str,
        score: int,
        total: int,
        percentage: int,
    ) -> Assessment:
        if percentage >= 80:
            summary = (
                f"Strong performance on {topic} ({score}/{total}, {percentage}%). "
                "Accuracy was consistently high across the set."
            )
            strengths = [
                f"Solid grasp of core {topic} concepts",
                "Consistent accuracy under timed questioning",
            ]
            areas = ["Stretch into edge-case and advanced scenarios"]
            recommendation = f"Practice harder {topic} problems to deepen mastery."
        elif percentage >= 50:
            summary = (
                f"Solid foundation on {topic} ({score}/{total}, {percentage}%) "
                "with clear room to grow on missed items."
            )
            strengths = [f"Understands foundational {topic} ideas"]
            areas = ["Review missed concepts carefully", "Practice similar MCQs"]
            recommendation = (
                f"Revisit weak areas in {topic} and re-attempt medium sets."
            )
        else:
            summary = (
                f"Early-stage progress on {topic} ({score}/{total}, {percentage}%). "
                "Focus next on fundamentals before advancing difficulty."
            )
            strengths = ["Completed the full interview"]
            areas = [f"Core {topic} fundamentals", "Time complexity and tradeoffs"]
            recommendation = (
                f"Start with easy {topic} drills, then increase difficulty."
            )
        return Assessment(
            summary=summary,
            strengths=strengths,
            areasToImprove=areas,
            recommendation=recommendation,
        )


llm_service = LLMService()
