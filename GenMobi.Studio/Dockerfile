FROM ghcr.io/astral-sh/uv:debian

LABEL authors="wizcoderr"

WORKDIR /app

# Create virtual environment
RUN uv venv .venv --python 3.12

# Ensure the venv python is used
ENV PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml ./
COPY uv.lock ./
RUN uv sync
COPY .env .env
COPY . .
