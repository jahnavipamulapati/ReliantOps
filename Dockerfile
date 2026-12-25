# Base image pinned by digest (python:3.12-slim as built 2026-12-19); refresh deliberately and re-scan.
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

WORKDIR /app

COPY pyproject.toml .
COPY constraints.txt .
COPY app/src ./app/src

RUN pip install --no-cache-dir -c constraints.txt . \
    && useradd --system --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "reliantops.main:app", "--host", "0.0.0.0", "--port", "8000"]
