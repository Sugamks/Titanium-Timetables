"""Plain names: letters, numbers, spaces, and a few school punctuation marks."""

from __future__ import annotations

import unicodedata

_ALLOWED_PUNCT = set(" -'.")


def is_plain_name(value: str | None) -> bool:
    text = value or ""
    if not text.strip():
        return False
    for ch in text:
        if ch in _ALLOWED_PUNCT:
            continue
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "N"):
            continue
        return False
    return True


def require_plain_name(value: str | None, label: str = "Name") -> str:
    text = " ".join((value or "").split())
    if not text:
        raise ValueError(f"{label} is required")
    if not is_plain_name(text):
        raise ValueError(f"{label} can use letters, numbers, spaces, hyphens, apostrophes, and periods only")
    return text
