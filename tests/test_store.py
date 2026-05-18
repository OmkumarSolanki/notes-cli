"""Tests for the on-disk note store."""

from __future__ import annotations

from pathlib import Path

from notes.store import NoteStore


def test_add_then_list(tmp_path: Path) -> None:
    store = NoteStore(path=tmp_path / "notes.json")
    n1 = store.add("first")
    n2 = store.add("second")
    assert n1.id == 1
    assert n2.id == 2
    assert [n.text for n in store.list_all()] == ["first", "second"]


def test_get_missing_returns_none(tmp_path: Path) -> None:
    store = NoteStore(path=tmp_path / "notes.json")
    store.add("only")
    assert store.get(99) is None


def test_persistence_across_instances(tmp_path: Path) -> None:
    p = tmp_path / "notes.json"
    NoteStore(path=p).add("persisted")
    fresh = NoteStore(path=p)
    assert [n.text for n in fresh.list_all()] == ["persisted"]
