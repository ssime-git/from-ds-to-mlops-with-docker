FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim AS builder

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

FROM python:3.11-slim

WORKDIR /app

COPY --from=builder /app/.venv .venv
COPY src ./src
COPY config.yaml .

ENV PATH="/app/.venv/bin:$PATH"

VOLUME ["/app/data", "/app/models"]

CMD ["python", "src/main.py"]
