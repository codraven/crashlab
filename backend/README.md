# Backend development
Python 3.12+ and uv required.

```sh
cd backend
uv sync
uv run pytest -q
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs. Current validation is structural only; it does not authorize execution or verify target registration. Scalar verification is a pure primitive, not yet connected to a target database. No fault execution is available yet.
