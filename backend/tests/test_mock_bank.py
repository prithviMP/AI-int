import pytest

from app.services.mock_bank import _MOCK_POOL, build_mock_questions


@pytest.mark.parametrize("count", [0, 1, 5, 10])
def test_requested_count_is_returned(count):
    questions = build_mock_questions(count)
    assert len(questions) == count
    assert [q.id for q in questions] == list(range(1, count + 1))


def test_questions_are_well_formed():
    for q in build_mock_questions(len(_MOCK_POOL)):
        assert q.text
        assert q.explanation
        assert len(q.options) == 4
        assert 0 <= q.correctAnswer <= 3


def test_pool_wraps_around_when_count_exceeds_pool():
    size = len(_MOCK_POOL)
    questions = build_mock_questions(size + 2)
    assert questions[size].text == questions[0].text
    assert questions[size].id == size + 1


def test_options_are_copied_from_pool():
    questions = build_mock_questions(1)
    questions[0].options.append("tampered")
    assert len(_MOCK_POOL[0]["options"]) == 4
