import logging
from typing import Awaitable, Callable, TypeVar

T = TypeVar("T")

logger = logging.getLogger(__name__)


class RetryExhausted(Exception):
    """Raised when every attempt failed; the last error is the cause."""


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    label: str,
) -> T:
    """Run an awaitable factory until it succeeds, logging each failure."""
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return await operation()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.warning("%s attempt %s failed: %s", label, attempt + 1, exc)

    raise RetryExhausted(str(last_error)) from last_error
