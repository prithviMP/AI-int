# AI Interviewer --- Technical Design Document

## 1. Purpose

This document defines the technical architecture for the AI Interviewer
MVP described in `plan.md`.

The MVP is intentionally small and must be implementable within
approximately **1.5--2 hours**.

### Target deployment

  Component   Technology         Hosting
  ----------- ------------------ ----------------------
  Frontend    Next.js            Vercel
  Backend     FastAPI + Python   Render
  AI          LLM API            External AI provider
  Database    None for MVP       ---

The design prioritizes:

-   Fast implementation
-   Clear separation between frontend and backend
-   Simple REST APIs
-   Structured LLM responses
-   Vercel compatibility
-   Render compatibility
-   Easy local development
-   Easy future expansion

Render's current FastAPI deployment documentation supports a native
Python Web Service with `pip install -r requirements.txt` and a Uvicorn
start command using Render's `$PORT`. citeturn0search0turn0search5

------------------------------------------------------------------------

# 2. High-Level Architecture

``` text
                    INTERNET
                       |
             +---------+---------+
             |                   |
             v                   v
       +-----------+       +-------------+
       |  Vercel   |       |   Render    |
       | Next.js   | ----> |  FastAPI    |
       | Frontend  | HTTPS |   Backend   |
       +-----------+       +------+------+
                                  |
                                  v
                           +-------------+
                           | LLM Provider|
                           +-------------+
```

### Responsibilities

#### Next.js / Vercel

Responsible for:

-   UI
-   Navigation
-   Form handling
-   Interview progress display
-   Answer selection
-   Calling backend APIs
-   Loading/error states
-   Displaying final results

#### FastAPI / Render

Responsible for:

-   Interview creation
-   Interview state
-   Question generation
-   Answer validation
-   Score calculation
-   AI feedback
-   Final AI assessment
-   LLM API key protection
-   API validation

#### LLM Provider

Responsible for:

-   Generating questions
-   Generating explanations/feedback
-   Generating final qualitative assessment

The LLM API key must never be exposed to the browser.

------------------------------------------------------------------------

# 3. Frontend Architecture

## Technology

Use:

-   Next.js
-   TypeScript
-   React
-   App Router
-   CSS/Tailwind if already available in the project

Do not introduce a heavy state-management library for the MVP.

React state is sufficient.

------------------------------------------------------------------------

# 4. Frontend Route Structure

Recommended structure:

``` text
app/
├── page.tsx
├── interview/
│   └── page.tsx
└── result/
    └── page.tsx
```

### `/`

Interview setup page.

Responsibilities:

-   Select topic
-   Select difficulty
-   Select number of questions
-   Start interview

------------------------------------------------------------------------

### `/interview`

Interview page.

Responsibilities:

-   Display current question
-   Display options
-   Accept answer
-   Submit answer
-   Display progress
-   Move to next question
-   Navigate to result after completion

------------------------------------------------------------------------

### `/result`

Result page.

Responsibilities:

-   Display score
-   Display percentage
-   Display strengths
-   Display weaknesses
-   Display recommendations
-   Allow user to start another interview

------------------------------------------------------------------------

# 5. Frontend Component Structure

Suggested component structure:

``` text
components/
├── interview/
│   ├── InterviewSetup.tsx
│   ├── QuestionCard.tsx
│   ├── AnswerOptions.tsx
│   ├── InterviewProgress.tsx
│   └── InterviewResult.tsx
│
└── ui/
    ├── Button.tsx
    ├── Select.tsx
    └── Loading.tsx
```

Do not over-componentize.

If a component is only used once and is very small, it can remain inside
the page component.

------------------------------------------------------------------------

# 6. Frontend State

For the MVP, use React state.

Example conceptual state:

``` typescript
type InterviewState = {
  interviewId: string | null;
  topic: string;
  difficulty: string;
  totalQuestions: number;
  currentQuestion: Question | null;
  currentQuestionNumber: number;
  status: "idle" | "starting" | "in_progress" | "submitting" | "completed" | "error";
};
```

The browser should store only information necessary to render the
current interview.

### Important

Do **not** store the correct answer in frontend state.

The backend owns the correct answer.

------------------------------------------------------------------------

# 7. Frontend API Client

Create a small API client:

``` text
lib/
└── api.ts
```

Example responsibilities:

``` typescript
startInterview()
submitAnswer()
getInterviewResult()
```

The API base URL should come from an environment variable.

Example:

``` text
NEXT_PUBLIC_API_URL=https://your-api.onrender.com
```

Never hardcode the production backend URL into components.

------------------------------------------------------------------------

# 8. Backend Architecture

## Technology

Use:

-   Python
-   FastAPI
-   Pydantic
-   Uvicorn
-   LLM SDK
-   Python standard library where possible

Suggested structure:

``` text
backend/
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   └── interview.py
│   │
│   ├── models/
│   │   └── interview.py
│   │
│   ├── services/
│   │   ├── interview_service.py
│   │   ├── llm_service.py
│   │   ├── question_generator.py
│   │   ├── evaluator.py
│   │   └── assessment.py
│   │
│   └── store/
│       └── memory_store.py
│
├── requirements.txt
├── .python-version
└── render.yaml
```

For a very small implementation, some of these modules can be combined.
The important architectural boundary is between:

``` text
API
 |
Interview Service
 |
LLM Service
 |
LLM Provider
```

------------------------------------------------------------------------

# 9. Backend Entry Point

Recommended:

``` text
app/main.py
```

It should:

-   Create the FastAPI application
-   Configure CORS
-   Register routers
-   Expose health check
-   Configure basic application metadata

Example conceptual structure:

``` python
from fastapi import FastAPI

app = FastAPI(
    title="AI Interviewer API",
    version="1.0.0"
)

@app.get("/health")
async def health():
    return {"status": "ok"}
```

------------------------------------------------------------------------

# 10. CORS

The frontend and backend are hosted on different domains.

For example:

``` text
Frontend:
https://ai-interviewer.vercel.app

Backend:
https://ai-interviewer-api.onrender.com
```

Therefore FastAPI must configure CORS.

Do not use unrestricted CORS in the final deployment if the production
frontend URL is known.

Recommended environment variable:

``` text
FRONTEND_URL=https://your-app.vercel.app
```

Configure:

``` text
allow_origins=[FRONTEND_URL]
```

During local development, allow:

``` text
http://localhost:3000
```

------------------------------------------------------------------------

# 11. API Design

The MVP uses three primary endpoints plus a health endpoint.

``` text
GET  /health
POST /api/interview/start
POST /api/interview/{interview_id}/answer
GET  /api/interview/{interview_id}/result
```

------------------------------------------------------------------------

# 12. `GET /health`

Used by Render and developers to verify the service is alive.

### Response

``` json
{
  "status": "ok"
}
```

This endpoint must not depend on the LLM provider.

------------------------------------------------------------------------

# 13. `POST /api/interview/start`

Creates an interview.

### Request

``` json
{
  "topic": "DSA",
  "difficulty": "medium",
  "numberOfQuestions": 5
}
```

### Backend flow

``` text
Request
  |
  v
Validate input
  |
  v
Create interview ID
  |
  v
Generate questions using LLM
  |
  v
Validate LLM response
  |
  v
Store interview state
  |
  v
Return first question
```

### Response

``` json
{
  "interviewId": "uuid",
  "question": {
    "id": 1,
    "text": "What is the time complexity of binary search?",
    "options": [
      "O(n)",
      "O(log n)",
      "O(n log n)",
      "O(1)"
    ]
  },
  "questionNumber": 1,
  "totalQuestions": 5
}
```

### Security requirement

The response must **not** contain:

-   `correctAnswer`
-   Internal explanation used for evaluation
-   LLM prompt
-   LLM API credentials

------------------------------------------------------------------------

# 14. `POST /api/interview/{interview_id}/answer`

Submits the candidate's answer.

### Request

``` json
{
  "questionId": 1,
  "answer": 1
}
```

### Backend flow

``` text
Request
  |
  v
Validate interview ID
  |
  v
Validate question ID
  |
  v
Compare answer with canonical answer
  |
  v
Calculate score
  |
  v
Generate short AI feedback
  |
  v
Check whether interview is complete
  |
  +---- No ----> Return next question
  |
  +---- Yes ---> Mark interview complete
```

### Response when questions remain

``` json
{
  "correct": true,
  "score": 1,
  "feedback": "Correct. Binary search halves the search space.",
  "questionNumber": 2,
  "totalQuestions": 5,
  "nextQuestion": {
    "id": 2,
    "text": "Which data structure is commonly used for BFS?",
    "options": [
      "Stack",
      "Queue",
      "Heap",
      "Hash Map"
    ]
  },
  "completed": false
}
```

### Response when complete

``` json
{
  "correct": true,
  "score": 1,
  "feedback": "Correct.",
  "completed": true
}
```

The frontend then requests the final result.

------------------------------------------------------------------------

# 15. `GET /api/interview/{interview_id}/result`

Returns the final interview assessment.

### Backend flow

``` text
Request
  |
  v
Validate interview
  |
  v
Check completed
  |
  v
Calculate quantitative score
  |
  v
Send performance summary to LLM
  |
  v
Validate AI assessment
  |
  v
Return result
```

### Response

``` json
{
  "score": 4,
  "total": 5,
  "percentage": 80,
  "assessment": {
    "summary": "Strong performance overall.",
    "strengths": [
      "Strong understanding of algorithms",
      "Good complexity analysis"
    ],
    "areasToImprove": [
      "Tree algorithms"
    ],
    "recommendation": "Practice medium-level tree and graph problems."
  }
}
```

------------------------------------------------------------------------

# 16. Backend Data Models

Use Pydantic models.

## InterviewStartRequest

``` python
class InterviewStartRequest(BaseModel):
    topic: str
    difficulty: Literal["easy", "medium", "hard"]
    numberOfQuestions: Literal[5, 10]
```

------------------------------------------------------------------------

## Question

Internal model:

``` python
class Question(BaseModel):
    id: int
    text: str
    options: list[str]
    correctAnswer: int
    explanation: str
```

`correctAnswer` is internal and must never be returned to the frontend.

------------------------------------------------------------------------

## PublicQuestion

``` python
class PublicQuestion(BaseModel):
    id: int
    text: str
    options: list[str]
```

------------------------------------------------------------------------

## Interview

Conceptually:

``` python
class Interview:
    id: str
    topic: str
    difficulty: str
    questions: list[Question]
    answers: list[Answer]
    current_question_index: int
    score: int
    status: str
```

------------------------------------------------------------------------

# 17. In-Memory Storage

Because this is a 1.5--2 hour MVP, use an in-memory store.

Example:

``` python
interviews: dict[str, Interview] = {}
```

Key:

``` text
interview_id
```

Value:

``` text
Interview state
```

### Important limitation

This is intentionally an MVP choice.

In-memory state can be lost when:

-   Render restarts the service.
-   The service is redeployed.
-   The process crashes.
-   Multiple backend instances are running.

Therefore this architecture is suitable for the capstone/demo but **not
production-grade persistent interview storage**.

Do not add PostgreSQL or Redis unless the core MVP is already complete.

------------------------------------------------------------------------

# 18. LLM Service

Create a single abstraction:

``` text
services/llm_service.py
```

The rest of the backend should not directly call the LLM SDK.

Conceptually:

``` python
class LLMService:

    async def generate_questions(...):
        ...

    async def evaluate_answer(...):
        ...

    async def generate_final_assessment(...):
        ...
```

This provides a clean boundary between application logic and the AI
provider.

------------------------------------------------------------------------

# 19. Question Generation

The question generator receives:

``` text
topic
difficulty
number_of_questions
```

It should request structured output.

### Required schema

``` json
{
  "questions": [
    {
      "id": 1,
      "text": "...",
      "options": ["...", "...", "...", "..."],
      "correctAnswer": 0,
      "explanation": "..."
    }
  ]
}
```

### Validation rules

The backend must verify:

-   Number of questions is correct.
-   Every question has exactly four options.
-   `correctAnswer` is between 0 and 3.
-   Question text is non-empty.
-   Options are non-empty.
-   No duplicate questions.
-   Difficulty matches requested difficulty.
-   Topic matches requested topic.

If validation fails, retry the LLM request once.

If it still fails, return a controlled API error.

------------------------------------------------------------------------

# 20. Answer Evaluation

For MCQs, correctness must be deterministic.

The backend should do:

``` python
is_correct = submitted_answer == question.correctAnswer
```

Then:

``` python
score += 1 if is_correct else 0
```

The LLM is used for feedback, not as the source of truth for
correctness.

This reduces hallucination risk and makes scoring reliable.

------------------------------------------------------------------------

# 21. Final Assessment

The backend should send a compact performance summary to the LLM.

Example:

``` json
{
  "topic": "DSA",
  "difficulty": "medium",
  "totalQuestions": 5,
  "correctAnswers": 4,
  "incorrectAnswers": 1,
  "questions": [
    {
      "topic": "Binary Search",
      "correct": true
    },
    {
      "topic": "Trees",
      "correct": false
    }
  ]
}
```

The LLM should return structured output:

``` json
{
  "summary": "...",
  "strengths": ["...", "..."],
  "areasToImprove": ["..."],
  "recommendation": "..."
}
```

The backend validates this before returning it.

------------------------------------------------------------------------

# 22. Error Handling

The API should return predictable errors.

### Invalid input

``` text
400 Bad Request
```

### Interview not found

``` text
404 Not Found
```

### Invalid question

``` text
400 Bad Request
```

### LLM provider failure

``` text
502 Bad Gateway
```

### Unexpected backend error

``` text
500 Internal Server Error
```

The frontend should show user-friendly messages rather than raw
exception details.

------------------------------------------------------------------------

# 23. Environment Variables

## Backend --- Render

Required:

``` text
LLM_API_KEY=...
FRONTEND_URL=https://your-app.vercel.app
```

Optional:

``` text
LLM_MODEL=...
ENVIRONMENT=production
```

Never commit secrets to Git.

------------------------------------------------------------------------

## Frontend --- Vercel

Required:

``` text
NEXT_PUBLIC_API_URL=https://your-api.onrender.com
```

Only values that are safe for browser exposure should use the
`NEXT_PUBLIC_` prefix.

The LLM API key must remain exclusively on Render.

------------------------------------------------------------------------

# 24. Render Deployment

Use a Render **Web Service** with the native Python runtime.

Recommended backend deployment:

``` text
Runtime:
Python 3

Build Command:
pip install -r requirements.txt

Start Command:
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Render's FastAPI deployment documentation currently uses this same
pattern and requires the service to listen on the dynamically supplied
`$PORT`. citeturn0search0

### Python version

Pin a known compatible Python version rather than depending on Render's
changing default.

Use:

``` text
.python-version
```

For example:

``` text
3.13
```

Render currently supports explicit Python version selection through
`.python-version` or `PYTHON_VERSION`. citeturn0search6

The exact version should be selected based on the dependencies used by
the project.

------------------------------------------------------------------------

# 25. Render `render.yaml`

If infrastructure-as-code is desired, keep a simple `render.yaml`.

Conceptually:

``` yaml
services:
  - type: web
    name: ai-interviewer-api
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.13
      - key: FRONTEND_URL
        sync: false
      - key: LLM_API_KEY
        sync: false
```

Do not hardcode secret values into this file.

Render supports `render.yaml` for version-controlled service
configuration. citeturn0search9turn0search11

------------------------------------------------------------------------

# 26. Vercel Deployment

The frontend should remain a standard Next.js application.

Do not use static export unless there is a specific reason to do so.

The application can use:

``` text
Next.js App Router
React
TypeScript
```

Vercel should build the standard Next.js application.

The frontend communicates with Render exclusively through HTTPS API
requests.

------------------------------------------------------------------------

# 27. Deployment Architecture

Production:

``` text
                       HTTPS
                         |
                         v
              +---------------------+
              |       Vercel        |
              |                     |
              | Next.js Application |
              +----------+----------+
                         |
                         | HTTPS REST
                         |
                         v
              +---------------------+
              |       Render        |
              |                     |
              | FastAPI Application |
              +----------+----------+
                         |
                         | HTTPS
                         v
              +---------------------+
              |     LLM Provider    |
              +---------------------+
```

------------------------------------------------------------------------

# 28. Local Development

Recommended development setup:

``` text
Browser
   |
   +--> http://localhost:3000
   |
   +--> http://localhost:8000
            |
            +--> LLM API
```

### Frontend

``` bash
npm install
npm run dev
```

Runs on:

``` text
http://localhost:3000
```

### Backend

``` bash
pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000
```

Runs on:

``` text
http://localhost:8000
```

Swagger:

``` text
http://localhost:8000/docs
```

------------------------------------------------------------------------

# 29. Local Environment Variables

Frontend:

``` text
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Backend:

``` text
LLM_API_KEY=...
FRONTEND_URL=http://localhost:3000
```

Use `.env.local` / `.env` locally and ensure secrets are ignored by Git.

------------------------------------------------------------------------

# 30. Security Considerations

This is an MVP, but the following rules are mandatory.

### Never expose LLM API keys

The browser must never call the LLM provider directly.

Correct:

``` text
Browser
  |
  v
FastAPI
  |
  v
LLM
```

Incorrect:

``` text
Browser
  |
  v
LLM
```

------------------------------------------------------------------------

### Never send correct answers to the frontend

The backend should keep:

``` text
correctAnswer
```

private.

The frontend receives only:

``` text
question
options
```

------------------------------------------------------------------------

### Validate all input

FastAPI/Pydantic should validate:

-   Topic
-   Difficulty
-   Question count
-   Interview ID
-   Question ID
-   Answer index

------------------------------------------------------------------------

### Validate all LLM output

Never assume an LLM response is valid.

------------------------------------------------------------------------

# 31. API Request Flow

## Start Interview

``` text
Next.js
   |
   | POST /api/interview/start
   |
   v
FastAPI
   |
   | Validate request
   |
   v
Interview Service
   |
   v
LLM Service
   |
   v
LLM Provider
   |
   v
Validate generated questions
   |
   v
Store interview
   |
   v
Return public question
   |
   v
Next.js
```

------------------------------------------------------------------------

# 32. Answer Flow

``` text
Next.js
   |
   | POST /answer
   |
   v
FastAPI
   |
   v
Find interview
   |
   v
Find question
   |
   v
Compare answer with correctAnswer
   |
   v
Calculate score
   |
   v
Generate feedback
   |
   v
Return next question
```

------------------------------------------------------------------------

# 33. Completion Flow

``` text
Last Answer
    |
    v
FastAPI
    |
    v
Calculate final score
    |
    v
Prepare performance summary
    |
    v
LLM
    |
    v
Validate assessment
    |
    v
Store final result
    |
    v
Frontend requests result
    |
    v
Result Screen
```

------------------------------------------------------------------------

# 34. No Database Strategy

The MVP deliberately avoids a database.

### Why?

Because the goal is to demonstrate:

``` text
Next.js
   +
FastAPI
   +
LLM
   =
AI Interviewer
```

Adding a database would increase:

-   Setup time
-   Deployment complexity
-   Schema design
-   Migration work
-   Debugging

without materially improving the capstone demonstration.

### Future

A production version should move interview state to PostgreSQL or
another persistent datastore.

------------------------------------------------------------------------

# 35. Important Render Limitation

Because interview state is stored in memory:

``` text
Render Process
     |
     +--> interviews = {}
```

A restart destroys all active interviews.

This is acceptable for the capstone but must be documented.

The MVP should therefore assume:

-   One active backend process for the demo.
-   Short-lived interviews.
-   No expectation of persistent candidate history.

If persistence becomes necessary, introduce PostgreSQL or Redis in a
later phase.

------------------------------------------------------------------------

# 36. Observability

For the MVP, use simple structured logging.

Log:

``` text
interview_started
question_generated
answer_submitted
interview_completed
llm_error
validation_error
```

Do not log:

-   API keys
-   Full sensitive prompts containing secrets
-   Credentials

Example:

``` text
INFO interview_started interview_id=abc123 topic=DSA difficulty=medium
INFO answer_submitted interview_id=abc123 question_id=1 correct=true
INFO interview_completed interview_id=abc123 score=4 total=5
```

------------------------------------------------------------------------

# 37. Testing Strategy

Testing should focus on the critical path.

## Backend

Minimum tests:

1.  Health endpoint
2.  Start interview
3.  Invalid start request
4.  Answer correct question
5.  Answer incorrect question
6.  Invalid interview ID
7.  Complete interview
8.  Result endpoint
9.  Invalid LLM output handling

------------------------------------------------------------------------

## Frontend

Minimum manual checks:

1.  Setup form works.
2.  Start button shows loading state.
3.  Question renders.
4.  Option selection works.
5.  Submit works.
6.  Next question renders.
7.  Progress updates.
8.  Final result renders.
9.  Backend failure displays an error.
10. Refresh behavior is understood/documented.

------------------------------------------------------------------------

# 38. Performance Considerations

Do not optimize prematurely.

For the MVP:

-   Keep API payloads small.
-   Generate questions in one LLM request during interview creation.
-   Use asynchronous FastAPI endpoints for LLM/network operations.
-   Avoid unnecessary LLM calls.
-   Do not regenerate questions on every answer.
-   Keep final assessment generation to one LLM call.

Recommended LLM call pattern:

``` text
Start Interview
   |
   +--> 1 LLM call: Generate all questions

Each Answer
   |
   +--> 1 LLM call: Short feedback

Interview Complete
   |
   +--> 1 LLM call: Final assessment
```

If latency becomes an issue, answer feedback can later be generated
client-side from stored deterministic results or deferred until the end.

------------------------------------------------------------------------

# 39. MVP Dependency List

Backend minimum dependencies should remain small.

Conceptually:

``` text
fastapi
uvicorn
pydantic
python-dotenv
LLM provider SDK
```

Frontend should use the existing Next.js dependencies and avoid adding
libraries unless necessary.

------------------------------------------------------------------------

# 40. Repository Structure

Recommended monorepo:

``` text
ai-interviewer/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   └── store/
│   ├── requirements.txt
│   ├── .python-version
│   └── render.yaml
│
├── plan.md
├── technical-design.md
└── README.md
```

This structure works well if the frontend and backend are maintained in
one repository.

Render can use the backend directory as the service's root directory
when deploying a monorepo. citeturn0search3

------------------------------------------------------------------------

# 41. Recommended Implementation Sequence

Cursor should implement the system in this exact order.

## Step 1 --- Inspect the repository

Before changing anything:

-   Inspect existing files.
-   Determine whether Next.js already exists.
-   Determine whether FastAPI already exists.
-   Reuse existing configuration where possible.
-   Do not overwrite existing project structure without reason.

------------------------------------------------------------------------

## Step 2 --- Backend foundation

Implement:

-   FastAPI application
-   `/health`
-   CORS
-   Environment configuration
-   Pydantic models

------------------------------------------------------------------------

## Step 3 --- Interview state

Implement:

-   Interview model
-   In-memory store
-   Interview creation
-   Interview lookup
-   Interview completion

------------------------------------------------------------------------

## Step 4 --- LLM service

Implement:

-   Question generation
-   Structured output validation
-   Answer feedback
-   Final assessment

------------------------------------------------------------------------

## Step 5 --- API endpoints

Implement:

``` text
POST /api/interview/start
POST /api/interview/{id}/answer
GET /api/interview/{id}/result
```

------------------------------------------------------------------------

## Step 6 --- Frontend setup

Implement:

-   Setup page
-   Interview page
-   Result page

Use mock data first.

------------------------------------------------------------------------

## Step 7 --- Connect frontend to backend

Replace mock data with API calls.

------------------------------------------------------------------------

## Step 8 --- Error/loading states

Add:

-   Loading state
-   API error state
-   Invalid answer state
-   Interview-not-found state

------------------------------------------------------------------------

## Step 9 --- End-to-end test

Run:

``` text
Setup
→ Start
→ Question
→ Answer
→ Next Question
→ Complete
→ Result
```

------------------------------------------------------------------------

## Step 10 --- Deployment configuration

Prepare:

-   Render configuration
-   Environment variables
-   Vercel environment variable
-   CORS production URL
-   Health endpoint

------------------------------------------------------------------------

# 42. Definition of Technical Done

The technical implementation is complete when:

-   Next.js application runs locally.
-   FastAPI application runs locally.
-   Next.js can communicate with FastAPI.
-   FastAPI can communicate with the LLM provider.
-   `/health` returns 200.
-   An interview can be created.
-   Questions are AI-generated.
-   Correct answers remain server-side.
-   Candidate answers can be submitted.
-   Scores are calculated deterministically.
-   AI feedback is generated.
-   Next questions are returned.
-   Final assessment is generated.
-   Result screen displays the assessment.
-   Backend can be deployed to Render.
-   Frontend can be deployed to Vercel.
-   Production CORS is configured.
-   LLM credentials remain server-side.
-   The complete interview flow works in production.

------------------------------------------------------------------------

# 43. Future Architecture

When the product grows, the architecture can evolve into:

``` text
                         Next.js
                            |
                            v
                     API / Backend
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
        Interview       Question       Assessment
         Service        Service          Service
             |              |              |
             +--------------+--------------+
                            |
                            v
                       AI Gateway
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
           LLM          Embeddings      Moderation
                            |
                            v
                        PostgreSQL
```

Additional future components:

-   PostgreSQL
-   Redis
-   Authentication
-   Resume service
-   Job description parser
-   Coding execution service
-   Voice service
-   WebSocket/streaming layer
-   Candidate analytics

These are **not part of the MVP**.

------------------------------------------------------------------------

# 44. Final Technical Decision Summary

  Area                   Decision
  ---------------------- -------------------------------------------------
  Frontend               Next.js + TypeScript
  Frontend hosting       Vercel
  Backend                FastAPI + Python
  Backend hosting        Render Web Service
  API style              REST
  State                  In-memory for MVP
  Database               None
  AI integration         Server-side LLM service
  LLM credentials        Backend only
  Question format        Structured JSON
  Question correctness   Deterministic backend comparison
  AI usage               Question generation, feedback, final assessment
  Authentication         Out of scope
  Coding engine          Out of scope
  Voice/video            Out of scope
  CORS                   Explicit Vercel origin
  Production protocol    HTTPS
  Backend start          Uvicorn + `$PORT`
  Deployment config      `render.yaml`
  Frontend API URL       `NEXT_PUBLIC_API_URL`
  Backend frontend URL   `FRONTEND_URL`

------------------------------------------------------------------------

# 45. Source of Truth

The project should use:

``` text
plan.md
```

for **product requirements and scope**.

This document:

``` text
technical-design.md
```

is the source of truth for **technical architecture and implementation
decisions**.

If a conflict occurs:

1.  Product requirements determine **what** must be built.
2.  Technical design determines **how** it should be built.
3.  The MVP scope takes priority over future-feature ideas.
4.  Simplicity takes priority over unnecessary abstraction.

Cursor should read both files before generating implementation tasks.
