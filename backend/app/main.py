import logging
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.config import get_settings
from app.services.llm_service import llm_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(title="AI Interviewer API", version="0.1.0")

origins = [
    settings.frontend_url.rstrip("/"),
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
# Deduplicate while preserving order
seen: set[str] = set()
allow_origins = []
for o in origins:
    if o not in seen:
        seen.add(o)
        allow_origins.append(o)


@app.middleware("http")
async def catch_unhandled_errors(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Log unhandled errors with a traceback and return a JSON body.

    Registered before CORS so error responses still carry CORS headers and the
    browser can read the detail instead of reporting a network failure.
    """
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500, content={"detail": "Internal server error"}
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/health")
async def health() -> dict[str, str]:
    if llm_service.degraded:
        return {
            "status": "degraded",
            "detail": llm_service.client_error or "LLM client unavailable",
        }
    return {
        "status": "ok",
        "llm": "mock" if settings.use_mock_llm else "gemini",
    }
