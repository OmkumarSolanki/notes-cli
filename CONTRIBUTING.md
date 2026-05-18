# Contributing

Small project, but contributions welcome.

## Development setup

```bash
pip install -e ".[dev]"
pytest
```

## Conventions

- Public functions and classes get docstrings.
- New behaviour ships with tests in `tests/`.
- Run `ruff check notes tests` before opening a PR.
