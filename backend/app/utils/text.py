from typing import Any


def clean_str(value: Any) -> str:
    """Coerce a value to a stripped string."""
    return str(value).strip()


def clean_str_list(values: list[Any], *, drop_empty: bool = True) -> list[str]:
    """Coerce list items to stripped strings, dropping blanks by default."""
    cleaned = [clean_str(v) for v in values]
    return [v for v in cleaned if v] if drop_empty else cleaned
