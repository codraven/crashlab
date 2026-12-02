# Backend development
Python 3.12+ and uv required.

```sh
cd backend
uv sync
uv run pytest -q
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs. The validation endpoint checks the experiment schema. See the fixture instructions below for runnable experiments.

## PostgreSQL control plane

Set `CRASHLAB_DATABASE_URL` to a PostgreSQL URL using the
`postgresql+psycopg://` scheme. From `backend` run:

```sh
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another terminal with the same database URL run
`uv run --locked python -m app.worker`. The only runnable experiment currently
selects `"fixture": "checkout"`. Supply an empty fault list for a control or
one fault with target `checkout` for a mutated run. Supported faults are
`http_error`, `missing_field`, `changed_type`, `malformed_json`, `latency`
(1–499 ms), and `timeout` (750–5,000 ms). Checkout observations are `stock`,
`orders`, `inventory_accounted`, and `compatible_responses`.
See `/docs` for the run request and read endpoints.

If adopting a database with a manually created `projects` table, verify that
it matches revision `0001_projects` before stamping that revision and upgrading.
Use a separate disposable database for `CRASHLAB_TEST_DATABASE_URL` because the
test suite downgrades its schema during teardown.
