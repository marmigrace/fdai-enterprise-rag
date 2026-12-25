# Local development runbook

The first slice runs offline with synthetic Markdown documents, an in-memory index and stubs. It needs no database, container, model or cloud account. Never log document contents or connect real tenant data.

## Run the slice

You need Python 3.12 and [uv](https://docs.astral.sh/uv/).

```sh
uv sync --all-extras
export PYTHONPATH=src
uv run python -m fdai_rag ask "How many days of annual leave do staff get?"
uv run python -m fdai_rag ask --roles hr "What is the grade 5 salary band?"
uv run python -m fdai_rag eval
```

The [README](../../README.md) explains the results. The [slice design](../architecture/rag-slice.md) covers the security checks and the known limits.

## Run the checks

```sh
python3 scripts/check.py   # links, Ruff, mypy, pytest
make test                  # unit and contract tests
make eval                  # evaluation tests
```

## Not needed yet

`make up` and `make down` start and stop the planned PostgreSQL service. The slice doesn't use it. The in-memory index stays until a pgvector image is vetted and pinned.
