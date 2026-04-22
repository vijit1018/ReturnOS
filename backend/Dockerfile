FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml README.md ./
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -e .

CMD ["uvicorn", "returnos.main:app", "--host", "0.0.0.0", "--port", "8000"]
