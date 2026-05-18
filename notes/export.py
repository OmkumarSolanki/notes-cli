from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from notes.model import Note


class Exporter:
    def __init__(self, notes: list[Note]) -> None:
        self.notes = notes

    def to_json(self) -> str:
        return json.dumps([{"id": n.id, "text": n.text, "created_at": n.created_at} for n in self.notes], indent=2)

    def to_csv(self) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["id", "created_at", "text"])
        for n in self.notes:
            w.writerow([n.id, n.created_at, n.text])
        return buf.getvalue()

    def to_markdown(self) -> str:
        lines = []
        for n in self.notes:
            lines.append(f"## #{n.id}  _{n.created_at}_")
            lines.append("")
            lines.append(n.text)
            lines.append("")
        return "\n".join(lines)

    def write(self, path: Path, fmt: str) -> None:
        if fmt == "json":
            data = self.to_json()
        elif fmt == "csv":
            data = self.to_csv()
        elif fmt == "markdown":
            data = self.to_markdown()
        else:
            raise ValueError(f"unknown format {fmt!r}")
        Path(path).write_text(data, encoding="utf-8")


def export_all(notes: list[Note], path: Path, fmt: str = "json") -> None:
    Exporter(notes).write(path, fmt)


def summarize_for_export(notes: list[Note]) -> dict:
    return {
        "count": len(notes),
        "ids": [n.id for n in notes],
    }
