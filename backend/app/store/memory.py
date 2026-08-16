import threading
import time
from collections import OrderedDict
from typing import Optional

from app.config import get_settings
from app.models.schemas import Interview


class InMemoryStore:
    """Interview store bounded by both entry count and entry age."""

    def __init__(self, max_entries: int, ttl_seconds: int) -> None:
        self._lock = threading.Lock()
        self._interviews: OrderedDict[str, tuple[float, Interview]] = OrderedDict()
        self._max_entries = max_entries
        self._ttl_seconds = ttl_seconds

    def create(self, interview: Interview) -> Interview:
        with self._lock:
            self._evict_locked()
            self._interviews[interview.id] = (time.monotonic(), interview)
            while len(self._interviews) > self._max_entries:
                self._interviews.popitem(last=False)
            return interview

    def get(self, interview_id: str) -> Optional[Interview]:
        with self._lock:
            self._evict_locked()
            entry = self._interviews.get(interview_id)
            return entry[1] if entry else None

    def update(self, interview: Interview) -> Interview:
        with self._lock:
            if interview.id not in self._interviews:
                raise KeyError(interview.id)
            created_at, _ = self._interviews[interview.id]
            self._interviews[interview.id] = (created_at, interview)
            return interview

    def delete(self, interview_id: str) -> None:
        with self._lock:
            self._interviews.pop(interview_id, None)

    def _evict_locked(self) -> None:
        cutoff = time.monotonic() - self._ttl_seconds
        expired = [k for k, (created, _) in self._interviews.items() if created < cutoff]
        for key in expired:
            self._interviews.pop(key, None)


_settings = get_settings()
store = InMemoryStore(
    max_entries=_settings.max_interviews,
    ttl_seconds=_settings.interview_ttl_seconds,
)
