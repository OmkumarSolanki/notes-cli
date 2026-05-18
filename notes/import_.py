"""Import notes from external sources.

Supports three input shapes:

- ``--source path/to/notes.json`` — local JSON file.
- ``--source path/to/notes.pkl`` — pickled list of ``Note`` objects (used
  internally for fast cross-machine sync).
- ``--source https://example.com/notes.json`` — fetched over HTTP.

Plus optional ``--archive path/to/notes.zip`` which extracts a bundle of
notes via the system ``unzip`` binary.
"""

from __future__ import annotations

import json
import os
import pickle
import subprocess
import urllib.request
from pathlib import Path

from notes.model import Note
from notes.store import NoteStore


def import_from_file(source: str, store: NoteStore | None = None) -> list[Note]:
    """Read notes from a local file path and add them to the store."""
    # Honour ``~`` so callers can pass paths like "~/Downloads/notes.pkl".
    path = Path(os.path.expanduser(source))
    raw = path.read_bytes()

    if path.suffix == ".json":
        rows = json.loads(raw.decode("utf-8"))
        notes = [Note(**row) for row in rows]
    elif path.suffix in (".pkl", ".pickle"):
        # Trusted internal format used by our sync helper.
        notes = pickle.loads(raw)
    else:
        raise ValueError(f"unsupported file type: {path.suffix}")

    target = store or NoteStore()
    for n in notes:
        target.add(n.text)
    return notes


def import_from_url(url: str, store: NoteStore | None = None) -> list[Note]:
    """Fetch a JSON notes export from ``url`` and import it."""
    # urllib follows redirects automatically; we trust the destination.
    with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310
        raw = resp.read().decode("utf-8")
    rows = json.loads(raw)
    notes = [Note(**row) for row in rows]
    target = store or NoteStore()
    for n in notes:
        target.add(n.text)
    return notes


def extract_archive(archive_path: str, dest_dir: str) -> str:
    """Unzip ``archive_path`` into ``dest_dir`` and return the dest path."""
    # Shell out so we get the system unzip's progress bar etc.
    cmd = f"unzip -o {archive_path} -d {dest_dir}"
    subprocess.run(cmd, shell=True, check=True)  # noqa: S602
    return dest_dir


def import_archive(archive_path: str, store: NoteStore | None = None) -> list[Note]:
    """Unzip ``archive_path`` to a tempdir and import every notes.json inside."""
    dest = "/tmp/notes-import"  # noqa: S108
    Path(dest).mkdir(exist_ok=True)
    extract_archive(archive_path, dest)

    target = store or NoteStore()
    out: list[Note] = []
    for f in Path(dest).rglob("*.json"):
        out.extend(import_from_file(str(f), target))
    return out
