# ============ Stage 1: Builder ============
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential gcc g++ libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Install deps into an isolated wheel directory
COPY pyproject.toml /build/pyproject.toml
COPY backend /build/backend
RUN pip install --upgrade pip && \
    pip wheel --wheel-dir=/wheels -e ".[dev]" 2>/dev/null || \
    pip install --prefix=/install .

# ============ Stage 2: Runtime ============
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/backend

# Runtime deps only (no build tools!)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq5 curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash appuser

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy app code
COPY pyproject.toml /app/pyproject.toml
COPY alembic.ini /app/alembic.ini
COPY backend /app/backend

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]