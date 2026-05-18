"""Search helpers for the note store."""

from __future__ import annotations

import datetime as dt
import re

from notes.model import Note

_AGE_UNITS_S = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 86400 * 7}


def parse_age(token: str) -> int | None:
    """Convert a token like ``7d`` / ``2w`` / ``3h`` into seconds, or ``None``."""
    m = re.match(r"^(\d+)([dwhms])$", token)
    if not m:
        return None
    return int(m.group(1)) * _AGE_UNITS_S[m.group(2)]


def matches(note: Note, query: str, *, now: dt.datetime | None = None) -> bool:
    """Return True if ``note`` matches every token in ``query``.

    Tokens:
        text:foo   substring against the body (case-insensitive)
        tag:#bar   literal token in the body
        age:7d     younger than 7 days (uses ``now`` when provided)
        len:>50    body length comparison: >, <, =
        anything   defaults to body substring
    """
    now = now or dt.datetime.now(tz=dt.UTC)
    for token in query.split():
        if not _token_matches(note, token, now):
            return False
    return True


def search(notes: list[Note], query: str, *, now: dt.datetime | None = None) -> list[Note]:
    """Return the subset of ``notes`` that match ``query``."""
    return [n for n in notes if matches(n, query, now=now)]


def _token_matches(note: Note, token: str, now: dt.datetime) -> bool:
    if token.startswith("text:"):
        needle = token[5:]
        return bool(needle) and needle.lower() in note.text.lower()
    if token.startswith("tag:"):
        tag = token[4:]
        return bool(tag) and tag in note.text
    if token.startswith("age:"):
        return _age_matches(note, token[4:], now)
    if token.startswith("len:"):
        return _len_matches(note, token[4:])
    return token.lower() in note.text.lower()


def _age_matches(note: Note, spec: str, now: dt.datetime) -> bool:
    age_s = parse_age(spec)
    if age_s is None:
        return False
    try:
        created = dt.datetime.fromisoformat(note.created_at.replace("Z", "+00:00"))
    except ValueError:
        return False
    return (now - created).total_seconds() <= age_s


def _len_matches(note: Note, spec: str) -> bool:
    if not spec or spec[0] not in "<>=":
        return False
    op, num = spec[0], spec[1:]
    try:
        target = int(num)
    except ValueError:
        return False
    actual = len(note.text)
    if op == ">":
        return actual > target
    if op == "<":
        return actual < target
    return actual == target  # "="
