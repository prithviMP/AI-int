def percentage_of(score: int, total: int) -> int:
    """Score as a whole-number percentage, 0 when there are no questions."""
    return round((score / total) * 100) if total else 0
