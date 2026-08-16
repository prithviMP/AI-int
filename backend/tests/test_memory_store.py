import threading

import pytest

from app.models.schemas import Interview, Question
from app.store.memory import InMemoryStore, store


def make_interview(interview_id: str, question: Question) -> Interview:
    return Interview(
        id=interview_id,
        topic="DSA",
        difficulty="easy",
        questions=[question],
    )


def test_create_then_get(question):
    s = InMemoryStore()
    interview = make_interview("i1", question)
    assert s.create(interview) is interview
    assert s.get("i1") is interview


def test_get_unknown_returns_none():
    assert InMemoryStore().get("missing") is None


def test_update_existing(question):
    s = InMemoryStore()
    s.create(make_interview("i1", question))
    updated = make_interview("i1", question)
    updated.score = 3
    assert s.update(updated) is updated
    assert s.get("i1").score == 3


def test_update_unknown_raises(question):
    with pytest.raises(KeyError):
        InMemoryStore().update(make_interview("nope", question))


def test_delete_is_idempotent(question):
    s = InMemoryStore()
    s.create(make_interview("i1", question))
    s.delete("i1")
    s.delete("i1")
    assert s.get("i1") is None


def test_concurrent_creates_are_all_persisted(question):
    s = InMemoryStore()
    ids = [f"i{n}" for n in range(50)]

    def worker(interview_id: str) -> None:
        s.create(make_interview(interview_id, question))

    threads = [threading.Thread(target=worker, args=(i,)) for i in ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert all(s.get(i) is not None for i in ids)


def test_module_level_store_is_shared_instance():
    assert isinstance(store, InMemoryStore)
