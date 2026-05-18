"""Typer CLI: ``notes {add,list,show}``."""

from __future__ import annotations

import typer

from notes.search import search as search_notes
from notes.store import NoteStore

app = typer.Typer(add_completion=False, help="Tiny local notes CLI.")


@app.command()
def add(text: str) -> None:
    """Add a new note."""
    store = NoteStore()
    note = store.add(text)
    typer.echo(f"added {note.short()}")


@app.command("list")
def list_cmd() -> None:
    """List all notes."""
    store = NoteStore()
    notes = store.list_all()
    if not notes:
        typer.echo("(no notes)")
        return
    for n in notes:
        typer.echo(n.short())


@app.command()
def show(note_id: int) -> None:
    """Show one note in full."""
    store = NoteStore()
    note = store.get(note_id)
    if note is None:
        typer.echo(f"no note with id {note_id}", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"#{note.id}  ({note.created_at})")
    typer.echo(note.text)


@app.command()
def search(query: str) -> None:
    """Search notes whose body matches ``query`` (see ``notes.search``)."""
    store = NoteStore()
    matches = search_notes(store.list_all(), query)
    if not matches:
        typer.echo("(no matches)")
        return
    for n in matches:
        typer.echo(n.short())


if __name__ == "__main__":
    app()
