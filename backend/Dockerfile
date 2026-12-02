FROM ghcr.io/astral-sh/uv:0.11.0 AS uv
FROM python:3.12-slim
WORKDIR /app
ENV UV_NO_DEV=1 UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH"
RUN --mount=type=bind,from=uv,source=/uv,target=/bin/uv \
    --mount=type=bind,source=.,target=/source \
    cp /source/pyproject.toml /source/uv.lock /source/alembic.ini . \
    && cp -r /source/app /source/migrations . \
    && uv sync --locked --no-cache
USER 65532:65532
