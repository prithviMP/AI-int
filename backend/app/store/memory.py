import threading
from typing import Optional

from app.models.schemas import Interview


class InMemoryStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._interviews: dict[str, Interview] = {}

    def create(self, interview: Interview) -> Interview:
        with self._lock:
            self._interviews[interview.id] = interview
            return interview

    def get(self, interview_id: str) -> Optional[Interview]:
        with self._lock:
            return self._interviews.get(interview_id)

    def update(self, interview: Interview) -> Interview:
        with self._lock:
            if interview.id not in self._interviews:
                raise KeyError(interview.id)
            self._interviews[interview.id] = interview
            return interview

    def delete(self, interview_id: str) -> None:
        with self._lock:
            self._interviews.pop(interview_id, None)


store = InMemoryStore()
