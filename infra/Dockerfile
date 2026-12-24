FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY apps apps
COPY packages packages
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app/apps/head:/app/apps/tools:/app/packages/contracts:/app/packages/adapters"
RUN useradd --system kraken
USER kraken
