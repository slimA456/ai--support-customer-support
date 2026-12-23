FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt constraints.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip check

RUN groupadd --gid 10001 supportai \
    && useradd --uid 10001 --gid 10001 --no-create-home supportai \
    && mkdir -p /app/logs \
    && chown supportai:supportai /app/logs

COPY *.py ./

USER supportai

EXPOSE 8002

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002", "--workers", "1", "--no-proxy-headers"]
