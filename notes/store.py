"""JSON-on-disk note store.

Single-file persistence layer. Not concurrency-safe — fine for a CLI.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from notes.model import Note

DEFAULT_PATH = Path.home() / ".notes_data.json"


class NoteStore:
    """File-backed collection of notes."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path) if path else DEFAULT_PATH
        self._notes: list[Note] = []
        self._loaded = False

    def _load(self) -> None:
        if self._loaded:
            return
        if not self.path.exists():
            self._notes = []
        else:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self._notes = [Note(**row) for row in raw]
        self._loaded = True

    def _save(self) -> None:
        payload = json.dumps([asdict(n) for n in self._notes], indent=2)
        self.path.write_text(payload, encoding="utf-8")

    def add(self, text: str) -> Note:
        """Append a note and return it."""
        self._load()
        next_id = (max((n.id for n in self._notes), default=0)) + 1
        note = Note(id=next_id, text=text)
        self._notes.append(note)
        self._save()
        return note

    def list_all(self) -> list[Note]:
        """Return all notes, newest last."""
        self._load()
        return list(self._notes)

    def get(self, note_id: int) -> Note | None:
        """Look up one note by id."""
        self._load()
        for n in self._notes:
            if n.id == note_id:
                return n
        return None
