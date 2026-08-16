# AI Interviewer

Monorepo MVP: Next.js frontend + FastAPI backend. Configure a topic, difficulty, and question count; answer AI-generated MCQs; get a scored assessment powered by **Google Gemini**.

## Structure

```text
frontend/   Next.js (Vercel)
backend/    FastAPI (Render)
```

## Prerequisites

- Node.js 20+
- Python 3.12+
- Optional: Google AI Studio Gemini API key (`GEMINI_API_KEY`). Without it, the backend uses a local mock question bank.

## Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env — paste GEMINI_API_KEY from Google AI Studio
uvicorn app.main:app --reload --port 8000
```

Health check: `GET http://localhost:8000/health`

### API

| Method | Path | Purpose |
| ------ | ---- | ------- |
| GET | `/health` | Liveness |
| POST | `/api/interview/start` | Create interview, return first question |
| POST | `/api/interview/{id}/answer` | Submit answer, get next question or completion |
| GET | `/api/interview/{id}/result` | Final score + assessment |

Correct answers never leave the server in question payloads.

## Frontend

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

`NEXT_PUBLIC_API_URL` must point at the FastAPI origin (default `http://localhost:8000`).

## Local end-to-end

1. Start backend on `:8000`
2. Start frontend on `:3000`
3. Setup → Start interview → answer each MCQ → result → Start another

## Environment

**Backend**

| Variable | Required | Notes |
| -------- | -------- | ----- |
| `GEMINI_API_KEY` | No (mock if empty) | Google AI Studio key |
| `LLM_API_KEY` | No | Fallback alias for the same key |
| `LLM_MODEL` | No | Default `gemini-2.0-flash` |
| `FRONTEND_URL` | Yes in prod | Allowed CORS origin(s), comma-separated (Vercel URL) |
| `ENVIRONMENT` | No | `development` / `production` — `production` disables `/docs`, `/redoc`, `/openapi.json` and drops localhost CORS origins |
| `RATE_LIMIT_REQUESTS` | No | Requests per IP per window on `/api` (default `60`) |
| `RATE_LIMIT_WINDOW_SECONDS` | No | Rate limit window (default `60`) |
| `INTERVIEW_TTL_SECONDS` | No | In-memory interview expiry (default `3600`) |
| `MAX_INTERVIEWS` | No | Max interviews retained in memory (default `1000`) |

**Frontend**

| Variable | Required | Notes |
| -------- | -------- | ----- |
| `NEXT_PUBLIC_API_URL` | Yes | Backend base URL |

## Deploy

- **Frontend:** Vercel, root directory `frontend`, set `NEXT_PUBLIC_API_URL`
- **Backend:** Render Web Service, root `backend` (see `backend/render.yaml`), set `GEMINI_API_KEY` and `FRONTEND_URL`

## Docs

- `plan.md` — product scope
- `technical-design.md` — architecture
- `design.md` — UI system and wireframes
