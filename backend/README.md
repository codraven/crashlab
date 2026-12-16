# Backend development

Use Python 3.12+ and uv. Start a private local PostgreSQL 16 database and set
`CRASHLAB_DATABASE_URL` using the `postgresql+psycopg://` scheme.

```sh
cd backend
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8090
```

In another terminal with the same database URL run
`uv run --locked python -m app.worker`. The API documentation is available at
http://127.0.0.1:8090/docs. Existing installations with a manually created
`projects` table can stamp `0001_projects` after verifying the table matches that
revision, then upgrade to head.

## Local adapters

Set `CRASHLAB_ENABLE_LOCAL_TOXIPROXY=1` for both the API and worker to enable
TCP resets. Run a dedicated Toxiproxy 2.12.x controller on **127.0.0.1:8474**
in the worker's network namespace. CrashLab reserves the proxy name
`crashlab-checkout`. Never share that controller with another workload.

Optional AI is off by default. For a host-run API with an existing,
JSON-schema-capable local Ollama model on **127.0.0.1:11434**, set
`CRASHLAB_LOCAL_AI_MODEL` to its installed model name. This enables proposal
generation in Experiment Studio. Approval saves definitions. Queuing is a
separate user action. No external model service is required.

## Tests and benchmark

```sh
uv run --locked python -m pytest -q
uv run --locked python -m benchmarks.checkout
```

For the full test suite set `CRASHLAB_TEST_DATABASE_URL` to a disposable
PostgreSQL database. The integration suite downgrades its application schema at
teardown. TCP cases require the dedicated controller with its enable flag.
The benchmark defaults to the local web stack on port 4200. To use the API
directly set `CRASHLAB_WEB_URL=http://127.0.0.1:8090`.
