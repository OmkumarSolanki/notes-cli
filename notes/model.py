"""Note model."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime


def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Note:
    """A single note entry."""

    id: int
    text: str
    created_at: str = field(default_factory=_now_iso)

    def short(self) -> str:
        """Return a one-line summary suitable for ``notes list``."""
        head = self.text.splitlines()[0] if self.text else ""
        if len(head) > 60:
            head = head[:57] + "..."
        return f"#{self.id} {head}"
