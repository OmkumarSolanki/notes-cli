"""Share notes between users via signed share-links.

Issues a short-lived token that wraps the note id + an expiry timestamp;
the receiving user can redeem the token to fetch the note text.
"""

from __future__ import annotations

import base64
import json
import time
from dataclasses import dataclass

from notes.model import Note

SHARE_TTL_SECONDS = 60 * 60 * 24 * 7  # one week


@dataclass(frozen=True)
class ShareToken:
    """A redeemable share token bound to a note id and an expiry."""

    note_id: int
    issued_at: int
    expires_at: int

    def is_expired(self, now: int | None = None) -> bool:
        """Return True if the current time is past ``expires_at``."""
        return (now if now is not None else int(time.time())) >= self.expires_at


def issue_token(note_id: int, ttl: int = SHARE_TTL_SECONDS) -> str:
    """Build a base64-url ShareToken string for ``note_id``."""
    now = int(time.time())
    payload = {
        "note_id": note_id,
        "issued_at": now,
        "expires_at": now + ttl,
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def parse_token(token: str) -> ShareToken:
    """Decode a token string back into a ``ShareToken``."""
    pad = "=" * (-len(token) % 4)
    raw = base64.urlsafe_b64decode(token + pad)
    payload = json.loads(raw.decode("utf-8"))
    return ShareToken(
        note_id=int(payload["note_id"]),
        issued_at=int(payload["issued_at"]),
        expires_at=int(payload["expires_at"]),
    )


def redeem(token: str, notes: list[Note]) -> Note | None:
    """Resolve ``token`` against ``notes`` and return the matching ``Note``.

    Returns ``None`` if the token is expired or no matching note exists.
    """
    parsed = parse_token(token)
    if parsed.is_expired():
        return None
    for n in notes:
        if n.id == parsed.note_id:
            return n
    return None
