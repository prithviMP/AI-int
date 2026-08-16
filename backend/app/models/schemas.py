from typing import Literal

from pydantic import BaseModel, Field

TopicLiteral = Literal[
    "DSA",
    "Java",
    "SQL",
    "Low-Level Design",
    "High-Level Design",
]
DifficultyLiteral = Literal["easy", "medium", "hard"]


class InterviewStartRequest(BaseModel):
    topic: TopicLiteral
    difficulty: DifficultyLiteral
    numberOfQuestions: Literal[5, 10]


class AnswerRequest(BaseModel):
    questionId: int
    answer: int = Field(ge=0, le=3)


class Question(BaseModel):
    id: int
    text: str
    options: list[str]
    correctAnswer: int = Field(ge=0, le=3)
    explanation: str


class PublicQuestion(BaseModel):
    id: int
    text: str
    options: list[str]


class AnswerRecord(BaseModel):
    questionId: int
    answer: int
    correct: bool
    feedback: str


class Assessment(BaseModel):
    summary: str
    strengths: list[str]
    areasToImprove: list[str]
    recommendation: str
    # True when the assessment is a heuristic fallback because AI generation
    # failed, so clients can label it instead of presenting it as generated.
    degraded: bool = False


class Interview(BaseModel):
    id: str
    topic: str
    difficulty: str
    questions: list[Question]
    answers: list[AnswerRecord] = Field(default_factory=list)
    current_question_index: int = 0
    score: int = 0
    status: Literal["in_progress", "completed"] = "in_progress"
    assessment: Assessment | None = None


class StartInterviewResponse(BaseModel):
    interviewId: str
    question: PublicQuestion
    questionNumber: int
    totalQuestions: int


class AnswerResponse(BaseModel):
    correct: bool
    score: int
    feedback: str
    completed: bool
    questionNumber: int | None = None
    totalQuestions: int | None = None
    nextQuestion: PublicQuestion | None = None


class ResultResponse(BaseModel):
    score: int
    total: int
    percentage: int
    topic: str
    difficulty: str
    assessment: Assessment


class ErrorResponse(BaseModel):
    detail: str


def to_public_question(q: Question) -> PublicQuestion:
    return PublicQuestion(id=q.id, text=q.text, options=q.options)
