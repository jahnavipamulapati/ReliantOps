FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY app/src ./app/src

RUN pip install --no-cache-dir . \
    && useradd --system --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "reliantops.main:app", "--host", "0.0.0.0", "--port", "8000"]
