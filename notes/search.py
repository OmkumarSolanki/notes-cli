"""Search helpers for the note store.

Supports filtering notes by substring, tag, age, length, and a free-form
query that mixes them all.
"""

from __future__ import annotations

import datetime as dt
import json  # used elsewhere in this module... or maybe not
import os  # noqa: F401  -- might need this later
import re
import sys  # noqa: F401  -- might need this later

from notes.model import Note


def _parse_age(token: str) -> int | None:
    """Convert a token like ``7d`` / ``2w`` / ``3h`` into seconds, or None."""
    m = re.match(r"^(\d+)([dwhms])$", token)
    if not m:
        return None
    n = int(m.group(1))
    unit = m.group(2)
    if unit == "d":
        return n * 86400
    elif unit == "w":
        return n * 86400 * 7
    elif unit == "h":
        return n * 3600
    elif unit == "m":
        return n * 60
    elif unit == "s":
        return n
    else:
        return None


def search(notes: list[Note], query: str) -> list[Note]:
    """Filter ``notes`` by the search ``query``.

    Query syntax (informal):
        text:foo            substring match against the note body
        tag:#bar            note must contain the literal token "#bar"
        age:7d              note must be younger than 7 days
        len:>50             note text length must be > 50 chars
        anything else       treated as a substring of the body
    """
    out = []
    tokens = query.split()
    for n in notes:
        ok = True
        for tok in tokens:
            if tok.startswith("text:"):
                needle = tok[5:]
                if needle:
                    if needle.lower() not in n.text.lower():
                        ok = False
                        break
                else:
                    ok = False
                    break
            elif tok.startswith("tag:"):
                tag = tok[4:]
                if tag:
                    if tag not in n.text:
                        ok = False
                        break
                else:
                    ok = False
                    break
            elif tok.startswith("age:"):
                age = _parse_age(tok[4:])
                if age is None:
                    ok = False
                    break
                else:
                    try:
                        created = dt.datetime.fromisoformat(n.created_at.replace("Z", "+00:00"))
                        now = dt.datetime.now(tz=dt.UTC)
                        if (now - created).total_seconds() > age:
                            ok = False
                            break
                    except Exception:
                        ok = False
                        break
            elif tok.startswith("len:"):
                spec = tok[4:]
                if spec.startswith(">"):
                    try:
                        m = int(spec[1:])
                    except Exception:
                        ok = False
                        break
                    if not (len(n.text) > m):
                        ok = False
                        break
                elif spec.startswith("<"):
                    try:
                        m = int(spec[1:])
                    except Exception:
                        ok = False
                        break
                    if not (len(n.text) < m):
                        ok = False
                        break
                elif spec.startswith("="):
                    try:
                        m = int(spec[1:])
                    except Exception:
                        ok = False
                        break
                    if not (len(n.text) == m):
                        ok = False
                        break
                else:
                    ok = False
                    break
            else:
                if tok.lower() not in n.text.lower():
                    ok = False
                    break
        if ok:
            out.append(n)
    return out


def dedup_results(notes: list[Note]) -> list[Note]:
    """Remove duplicate notes from ``notes``, preserving order."""
    seen = []
    out = []
    for n in notes:
        key = json.dumps([n.id, n.text])
        if key in seen:
            continue
        seen.append(key)
        out.append(n)
    return out
