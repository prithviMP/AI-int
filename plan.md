# AI Interviewer --- MVP Product & Implementation Plan

## 1. Product Vision

Build a lightweight **AI Interviewer** that conducts a technical
interview autonomously.

The candidate:

1.  Selects an interview topic.
2.  Selects difficulty.
3.  Selects the number of questions.
4.  Starts the interview.
5.  Answers AI-generated multiple-choice questions.
6.  Receives AI-generated evaluation and feedback.
7.  Receives a final interview assessment.

### Core Product Principle

> **The AI controls the interview. The candidate only provides
> configuration and answers.**

The first version must focus on a complete, working **MCQ interview
vertical slice** rather than attempting to build a complete interview
platform.

------------------------------------------------------------------------

# 2. MVP Scope

## Candidate Configuration

The candidate should configure:

### Topic

Supported initial topics:

-   DSA
-   Java
-   SQL
-   Low-Level Design
-   High-Level Design

### Difficulty

-   Easy
-   Medium
-   Hard

### Number of Questions

-   5
-   10

No login, profile, resume, job description, or candidate history is
required for the MVP.

------------------------------------------------------------------------

# 3. Core Interview Flow

``` text
Candidate
   |
   v
Select Topic
   |
   v
Select Difficulty
   |
   v
Select Number of Questions
   |
   v
Start Interview
   |
   v
AI Generates Question
   |
   v
Candidate Answers
   |
   v
AI Evaluates Answer
   |
   v
Next Question
   |
   v
...
   |
   v
Interview Complete
   |
   v
AI Generates Final Assessment
```

The interview should present **one question at a time**.

------------------------------------------------------------------------

# 4. MVP User Experience

## Screen 1 --- Interview Setup

The candidate sees:

-   Application title: AI Interviewer
-   Topic selector
-   Difficulty selector
-   Number-of-questions selector
-   Start Interview button

Example:

``` text
AI INTERVIEWER

Select your interview

Topic:       [ DSA ▼ ]
Difficulty:  [ Medium ▼ ]
Questions:   [ 5 ▼ ]

[ Start Interview ]
```

------------------------------------------------------------------------

## Screen 2 --- Interview

Display:

-   Question number
-   Total number of questions
-   Question
-   Four answer options
-   Submit button
-   Progress indicator

Example:

``` text
Question 1 of 5

What is the time complexity of binary search?

○ O(n)
○ O(log n)
○ O(n log n)
○ O(1)

[ Submit ]
```

Only one question should be visible at a time.

------------------------------------------------------------------------

## Screen 3 --- Interview Result

Display:

-   Overall score
-   Percentage
-   Number of correct answers
-   Strengths
-   Areas to improve
-   AI-generated recommendation

Example:

``` text
INTERVIEW RESULT

Score: 4 / 5
Percentage: 80%

Strengths:
- Strong understanding of algorithms
- Good complexity analysis

Areas to improve:
- Tree algorithms

AI Recommendation:
Practice medium-level tree and graph problems.
```

------------------------------------------------------------------------

# 5. AI Responsibilities

The AI should be used for three major responsibilities.

## AI Responsibility 1 --- Question Generation

The backend sends the LLM:

``` text
Topic: DSA
Difficulty: Medium
Question type: MCQ
Number of questions: 5
```

The LLM returns structured question data.

Example:

``` json
{
  "question": "What is the time complexity of binary search?",
  "options": [
    "O(n)",
    "O(log n)",
    "O(n log n)",
    "O(1)"
  ],
  "correctAnswer": 1,
  "explanation": "Binary search halves the search space during each iteration."
}
```

### Requirements

Generated questions must:

-   Match the selected topic.
-   Match the selected difficulty.
-   Have exactly four options.
-   Have exactly one correct answer.
-   Include a short explanation.
-   Return machine-readable structured output.
-   Avoid ambiguous questions.
-   Avoid duplicate questions within the same interview.

------------------------------------------------------------------------

# 6. AI Responsibility 2 --- Answer Evaluation

When the candidate submits an answer, the system should evaluate it.

For an MCQ, correctness can technically be determined directly from the
stored `correctAnswer`.

However, the AI should generate meaningful feedback and explanation.

Example input:

``` text
Question:
What is the time complexity of binary search?

Candidate answer:
O(log n)

Correct answer:
O(log n)
```

Example AI evaluation:

``` json
{
  "correct": true,
  "score": 1,
  "feedback": "Correct. Binary search reduces the search space by half on every iteration."
}
```

The system should not rely solely on the LLM to determine whether an MCQ
answer is correct. The canonical answer returned during question
generation should remain the source of truth.

------------------------------------------------------------------------

# 7. AI Responsibility 3 --- Final Interview Assessment

At the end of the interview, send the interview performance to the LLM.

Example:

``` text
Topic: DSA
Difficulty: Medium

Question 1: Correct
Question 2: Correct
Question 3: Wrong
Question 4: Correct
Question 5: Wrong
```

The AI generates:

-   Overall assessment
-   Strengths
-   Weaknesses
-   Recommended areas to study
-   Short personalized feedback

Example:

``` text
Overall Score: 60%

Strengths:
- Good understanding of arrays and basic complexity.
- Strong knowledge of searching algorithms.

Areas to improve:
- Trees
- Graph algorithms

Recommendation:
Practice medium-level graph and tree problems.
```

------------------------------------------------------------------------

# 8. Important MVP Product Decision

Do **not** build the first version as:

``` text
Generate 5 questions
        |
        v
Show all questions
        |
        v
Calculate score
```

Instead, implement an actual interview loop:

``` text
Start Interview
      |
      v
Generate Question 1
      |
      v
Candidate Answers
      |
      v
Evaluate
      |
      v
Generate/Load Question 2
      |
      v
Candidate Answers
      |
      v
Evaluate
      |
      v
...
      |
      v
Final AI Assessment
```

This makes the application feel like an AI interviewer rather than an
AI-generated quiz.

------------------------------------------------------------------------

# 9. Adaptive Difficulty --- Stretch Goal

If the core MVP is completed early, introduce adaptive difficulty.

Example:

``` text
Question 1 → Medium → Correct
Question 2 → Medium → Correct
Question 3 → Hard
Question 4 → Hard → Wrong
Question 5 → Medium
```

The AI can adjust the difficulty based on candidate performance.

The final assessment can mention:

> The AI adjusted the interview difficulty based on your performance.

### Important

Adaptive difficulty is a **stretch goal**.

Do not allow it to delay the core MVP.

------------------------------------------------------------------------

# 10. Architecture

Keep the architecture intentionally simple.

``` text
                 +----------------+
                 |   Candidate    |
                 +-------+--------+
                         |
                         v
                 +---------------+
                 |   Frontend    |
                 | React/Next.js |
                 +-------+-------+
                         |
                         v
                 +---------------+
                 |    Backend    |
                 | Interview API |
                 +-------+-------+
                         |
                         v
                 +---------------+
                 |      LLM      |
                 |               |
                 | Question Gen  |
                 | Evaluation     |
                 | Final Analysis |
                 +---------------+
```

The architecture should prioritize speed of implementation over
production-grade infrastructure.

------------------------------------------------------------------------

# 11. Recommended Technical Approach

The exact framework can be selected based on the existing project setup.

Recommended logical layers:

``` text
Frontend
    |
    v
Interview API
    |
    +--> Interview State
    |
    +--> LLM Service
    |
    +--> Question Generator
    |
    +--> Answer Evaluator
    |
    +--> Result Generator
```

For the MVP, persistent database storage is optional and should not be
required.

Use in-memory/session state where practical.

------------------------------------------------------------------------

# 12. Minimal API Design

Only three primary API endpoints are required.

## `POST /interview/start`

### Request

``` json
{
  "topic": "DSA",
  "difficulty": "medium",
  "numberOfQuestions": 5
}
```

### Response

``` json
{
  "interviewId": "abc123",
  "question": {
    "id": 1,
    "text": "What is the time complexity of binary search?",
    "options": [
      "O(n)",
      "O(log n)",
      "O(n log n)",
      "O(1)"
    ]
  }
}
```

------------------------------------------------------------------------

## `POST /interview/answer`

### Request

``` json
{
  "interviewId": "abc123",
  "questionId": 1,
  "answer": 1
}
```

### Response

If more questions remain:

``` json
{
  "correct": true,
  "score": 1,
  "feedback": "Correct. Binary search reduces the search space by half.",
  "nextQuestion": {
    "id": 2,
    "text": "Which data structure is commonly used for BFS?",
    "options": [
      "Stack",
      "Queue",
      "Heap",
      "Hash Map"
    ]
  }
}
```

If the interview is complete, the response can indicate completion and
the frontend can request the final result.

------------------------------------------------------------------------

## `GET /interview/:id/result`

### Response

``` json
{
  "score": 4,
  "total": 5,
  "percentage": 80,
  "feedback": {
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

# 13. Interview State Machine

The application should maintain a simple interview state.

``` text
START
  |
  v
QUESTION
  |
  v
ANSWER
  |
  v
EVALUATE
  |
  +----> MORE QUESTIONS ----> QUESTION
  |
  v
COMPLETE
  |
  v
FINAL ASSESSMENT
```

Possible internal states:

-   `NOT_STARTED`
-   `IN_PROGRESS`
-   `EVALUATING`
-   `COMPLETED`
-   `ERROR`

The frontend should derive its UI from the interview state rather than
maintaining unrelated boolean flags wherever possible.

------------------------------------------------------------------------

# 14. Suggested Data Model

A lightweight interview object is sufficient.

``` json
{
  "id": "abc123",
  "topic": "DSA",
  "difficulty": "medium",
  "totalQuestions": 5,
  "currentQuestionIndex": 0,
  "questions": [],
  "answers": [],
  "score": 0,
  "status": "IN_PROGRESS"
}
```

Question object:

``` json
{
  "id": 1,
  "question": "...",
  "options": [
    "...",
    "...",
    "...",
    "..."
  ],
  "correctAnswer": 1,
  "explanation": "..."
}
```

Answer object:

``` json
{
  "questionId": 1,
  "selectedAnswer": 1,
  "correct": true,
  "score": 1,
  "feedback": "..."
}
```

------------------------------------------------------------------------

# 15. AI Prompt Requirements

All LLM calls must request structured output.

Do not depend on parsing arbitrary natural-language responses.

Question-generation prompt should enforce:

-   Valid JSON/schema
-   Exactly four options
-   One correct answer
-   Selected topic
-   Selected difficulty
-   No duplicate questions
-   Concise explanations

Evaluation prompt should enforce:

-   Correct/incorrect status
-   Score
-   Short feedback

Final-analysis prompt should enforce:

-   Overall assessment
-   Strengths
-   Weaknesses
-   Recommendations

The application should validate every AI response before using it.

------------------------------------------------------------------------

# 16. MVP Features

  Feature                            MVP   Priority
  ---------------------------- --------- ----------
  Topic selection                    Yes         P0
  Difficulty selection               Yes         P0
  Question count selection           Yes         P0
  MCQ interview                      Yes         P0
  AI question generation             Yes         P0
  AI answer feedback                 Yes         P0
  Interview state management         Yes         P0
  Next-question flow                 Yes         P0
  Final AI assessment                Yes         P0
  Progress indicator                 Yes         P1
  Loading states                     Yes         P1
  Error handling                     Yes         P1
  Adaptive difficulty            Stretch         P1
  Subjective questions                No    Phase 2
  Coding questions                    No    Phase 3
  Voice interview                     No     Future
  Video interview                     No     Future
  Resume analysis                     No     Future
  Job-description analysis            No     Future
  Authentication                      No     Future
  Persistent database                 No     Future
  Candidate history                   No     Future
  Admin dashboard                     No     Future

------------------------------------------------------------------------

# 17. Explicitly Out of Scope

The following must not be implemented during the 1.5--2 hour MVP unless
the core flow is already complete:

-   Authentication
-   User registration
-   User profiles
-   Resume upload
-   Resume parsing
-   Job description analysis
-   Voice input
-   Speech-to-text
-   Video interviews
-   WebRTC
-   Coding editor
-   Code execution
-   Test-case engine
-   Persistent candidate history
-   Admin dashboard
-   Complex analytics
-   Multiple AI agents
-   Production-grade authentication
-   Production database architecture
-   Notifications
-   Email
-   Payment system

------------------------------------------------------------------------

# 18. Phase Roadmap

## Phase 1 --- MCQ AI Interview

``` text
Topic selection
      |
Difficulty selection
      |
AI-generated MCQs
      |
Candidate answers
      |
AI feedback
      |
Next question
      |
Final AI report
```

This is the capstone MVP.

------------------------------------------------------------------------

## Phase 2 --- Subjective Interview

Add long-form questions:

``` text
AI Question
     |
     v
Large Text Answer
     |
     v
LLM Evaluation
     |
     v
Score + Feedback
```

The AI can evaluate:

-   Correctness
-   Completeness
-   Reasoning
-   Clarity
-   Technical depth

------------------------------------------------------------------------

## Phase 3 --- Coding Interview

Add:

``` text
Coding Question
      |
      v
Code Editor
      |
      v
Run Code
      |
      v
Test Cases
      |
      v
AI Code Evaluation
      |
      v
Score + Feedback
```

------------------------------------------------------------------------

## Future --- Full AI Interviewer

Eventually support:

``` text
AI Interviewer
|
+-- MCQ
|
+-- Subjective
|
+-- Coding
|
+-- Low-Level Design
|
+-- High-Level Design
|
+-- Behavioral
|
+-- Voice
|
+-- Adaptive Difficulty
|
+-- Resume-Based Questions
|
+-- Job-Description-Based Interviews
```

------------------------------------------------------------------------

# 19. Two-Hour Implementation Plan

## 0--10 minutes --- Product Definition

Understand and finalize:

-   User
-   Problem
-   MVP
-   User flow
-   Explicitly out-of-scope features

Deliverable:

A clear implementation target.

------------------------------------------------------------------------

## 10--20 minutes --- UI Flow

Create three screens:

1.  Interview Setup
2.  Interview
3.  Interview Result

Use mock data initially.

Deliverable:

The complete UI flow works without AI.

------------------------------------------------------------------------

## 20--40 minutes --- Frontend

Implement:

-   Topic selector
-   Difficulty selector
-   Question count selector
-   Start button
-   Question display
-   MCQ options
-   Submit button
-   Progress indicator
-   Result screen

Deliverable:

A functional mock interview.

------------------------------------------------------------------------

## 40--60 minutes --- AI Integration

Integrate the LLM.

Implement:

1.  Question generation
2.  Structured response validation
3.  Answer feedback
4.  Final assessment

Deliverable:

Real AI-generated interview content.

------------------------------------------------------------------------

## 60--80 minutes --- Interview State Machine

Implement:

``` text
START
  ↓
QUESTION
  ↓
ANSWER
  ↓
EVALUATE
  ↓
NEXT QUESTION
  ↓
...
  ↓
COMPLETE
```

Deliverable:

A complete end-to-end interview.

------------------------------------------------------------------------

## 80--100 minutes --- Final AI Report

Generate:

-   Score
-   Percentage
-   Strengths
-   Weaknesses
-   Recommendations
-   Short personalized feedback

Deliverable:

A meaningful final assessment.

------------------------------------------------------------------------

## 100--120 minutes --- Polish and Demo

Add:

-   Loading states
-   Error handling
-   Progress indicator
-   Clean UI
-   Empty/error states
-   Basic validation

Then run the complete demo.

------------------------------------------------------------------------

# 20. Definition of Done

The MVP is complete only when this complete scenario works:

``` text
Open Application
      |
      v
Select DSA
      |
      v
Select Medium
      |
      v
Select 5 Questions
      |
      v
Start Interview
      |
      v
AI Generates Question 1
      |
      v
Candidate Answers
      |
      v
System Evaluates Answer
      |
      v
AI/Backend Provides Feedback
      |
      v
Next Question
      |
      v
Repeat Until Complete
      |
      v
AI Generates Final Assessment
      |
      v
Candidate Sees Score + Feedback
```

If this flow works reliably, the capstone MVP is successful.

------------------------------------------------------------------------

# 21. Development Principles

## Principle 1 --- Build the vertical slice first

Do not build infrastructure before the core user journey works.

Prioritize:

``` text
UI → API → LLM → Evaluation → Result
```

------------------------------------------------------------------------

## Principle 2 --- Mock before integrating

Build the UI using mock questions first.

Only integrate the LLM after the frontend flow works.

------------------------------------------------------------------------

## Principle 3 --- Structured AI output

Never build application logic around unpredictable free-form LLM text.

Use structured JSON/schema output and validate it.

------------------------------------------------------------------------

## Principle 4 --- Keep the AI boundary clear

The application should own:

-   Interview state
-   Question progression
-   Answer storage
-   Score calculation
-   Session management

The LLM should own:

-   Question generation
-   Explanation/feedback
-   Final qualitative assessment

------------------------------------------------------------------------

## Principle 5 --- Do not over-engineer

This is a capstone MVP.

Do not introduce:

-   Microservices
-   Event buses
-   Complex databases
-   Kubernetes
-   Multiple agents
-   Complex orchestration

unless they are required by the existing project stack.

------------------------------------------------------------------------

# 22. Future Product Direction

The long-term product should evolve from an AI-generated quiz into an
**adaptive AI interviewer**.

Future behavior:

``` text
Candidate Performance
        |
        v
AI Analyzes Performance
        |
        v
Adjusts Question Difficulty
        |
        v
Selects Next Question
        |
        v
Evaluates Answer
        |
        v
Updates Candidate Profile
        |
        v
Continues Interview
```

The ultimate goal is for the AI to behave like a real technical
interviewer:

-   Ask relevant questions.
-   Adjust difficulty.
-   Probe weak areas.
-   Evaluate reasoning.
-   Provide follow-up questions.
-   Assess technical depth.
-   Produce a structured interview report.

The Phase 1 MCQ MVP should therefore be designed as the foundation for
this future behavior without implementing the complexity now.

------------------------------------------------------------------------

# 23. Cursor Implementation Guidance

This file is the source of truth for the MVP.

When generating implementation tasks, Cursor should:

1.  Read this file before making architectural decisions.
2.  Treat P0 features as mandatory.
3.  Treat P1 features as secondary.
4.  Treat stretch/future features as out of scope unless explicitly
    requested.
5.  Prefer the simplest implementation that satisfies the requirements.
6.  Avoid introducing unnecessary dependencies.
7.  Preserve the interview state machine.
8.  Validate all LLM-generated structured output.
9.  Keep AI-specific logic isolated behind a service/module.
10. Implement the complete vertical slice before polishing or
    refactoring.

### Recommended implementation order

``` text
1. Project inspection
2. Define application types/models
3. Build interview setup UI
4. Build interview UI with mock data
5. Build result UI with mock data
6. Implement interview state management
7. Implement LLM question generation
8. Implement answer evaluation
9. Implement final assessment
10. Connect frontend to backend/LLM
11. Add validation and error handling
12. Run end-to-end test
13. Polish UI
14. Optional adaptive difficulty
```

------------------------------------------------------------------------

# 24. Final MVP Statement

> **Build a web-based AI Interviewer that allows a candidate to select a
> technical topic, difficulty, and number of questions, then conducts a
> complete MCQ interview using AI-generated questions, evaluates the
> candidate's answers, and produces an AI-generated final assessment.**

Everything else is secondary to making this flow work end-to-end.
