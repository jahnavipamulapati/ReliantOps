FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY app/src ./app/src

RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["uvicorn", "reliantops.main:app", "--host", "0.0.0.0", "--port", "8000"]
