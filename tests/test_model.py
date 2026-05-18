"""Tests for ``notes.model``."""

from notes.model import Note


def test_short_truncates_long_text() -> None:
    note = Note(id=1, text="x" * 200)
    s = note.short()
    assert s.startswith("#1 ")
    assert s.endswith("...")
    assert len(s) <= 70  # "#1 " (3) + 60 chars max


def test_short_uses_first_line_only() -> None:
    note = Note(id=2, text="line one\nline two\nline three")
    assert note.short() == "#2 line one"
