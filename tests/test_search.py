"""Tests for ``notes.search`` and the ``notes search`` CLI command."""

from __future__ import annotations

import datetime as dt

from typer.testing import CliRunner

from notes.cli import app
from notes.model import Note
from notes.search import matches, parse_age, search


_NOW = dt.datetime(2026, 5, 18, 12, 0, tzinfo=dt.UTC)


def _note(nid: int, text: str, *, days_ago: int = 0) -> Note:
    when = (_NOW - dt.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return Note(id=nid, text=text, created_at=when)


# --------------------------------------------------------------------------- #
# parse_age
# --------------------------------------------------------------------------- #


def test_parse_age_units():
    assert parse_age("7d") == 7 * 86400
    assert parse_age("2w") == 14 * 86400
    assert parse_age("3h") == 3 * 3600
    assert parse_age("90m") == 90 * 60
    assert parse_age("45s") == 45


def test_parse_age_invalid_returns_none():
    assert parse_age("") is None
    assert parse_age("7x") is None
    assert parse_age("d7") is None


# --------------------------------------------------------------------------- #
# matches / search
# --------------------------------------------------------------------------- #


def test_matches_text_token_case_insensitive():
    n = _note(1, "Buy MILK at the store")
    assert matches(n, "text:milk", now=_NOW)
    assert not matches(n, "text:bread", now=_NOW)


def test_matches_tag_token_literal():
    n = _note(1, "remember the #groceries list")
    assert matches(n, "tag:#groceries", now=_NOW)
    assert not matches(n, "tag:#errands", now=_NOW)


def test_matches_age_token_within_window():
    n = _note(1, "fresh", days_ago=3)
    assert matches(n, "age:7d", now=_NOW)
    assert not matches(n, "age:1d", now=_NOW)


def test_matches_len_operators():
    short = _note(1, "abc")
    long = _note(2, "x" * 100)
    assert matches(short, "len:<10", now=_NOW)
    assert matches(long, "len:>50", now=_NOW)
    assert matches(short, "len:=3", now=_NOW)


def test_search_combines_tokens():
    notes = [
        _note(1, "buy milk #groceries", days_ago=1),
        _note(2, "buy milk #groceries", days_ago=30),
        _note(3, "call mom #personal", days_ago=1),
    ]
    out = search(notes, "milk tag:#groceries age:7d", now=_NOW)
    assert [n.id for n in out] == [1]


def test_search_bare_token_is_substring():
    notes = [_note(1, "alpha"), _note(2, "beta")]
    assert [n.id for n in search(notes, "alph", now=_NOW)] == [1]


# --------------------------------------------------------------------------- #
# CLI integration
# --------------------------------------------------------------------------- #


def test_cli_search_lists_matches(monkeypatch):
    """``notes search "milk"`` should call into ``notes.search.search``."""
    import notes.cli as cli_mod

    fake_notes = [_note(1, "buy milk"), _note(2, "call mom")]

    class _FakeStore:
        def __init__(self, *a, **kw):
            pass

        def list_all(self):
            return fake_notes

    monkeypatch.setattr(cli_mod, "NoteStore", _FakeStore)

    result = CliRunner().invoke(app, ["search", "milk"])
    assert result.exit_code == 0
    assert "#1" in result.stdout
    assert "#2" not in result.stdout


def test_cli_search_no_matches(monkeypatch):
    import notes.cli as cli_mod

    class _FakeStore:
        def __init__(self, *a, **kw):
            pass

        def list_all(self):
            return [_note(1, "irrelevant")]

    monkeypatch.setattr(cli_mod, "NoteStore", _FakeStore)
    result = CliRunner().invoke(app, ["search", "milk"])
    assert result.exit_code == 0
    assert "(no matches)" in result.stdout
