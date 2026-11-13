FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY scripts/quest_registration_server.py /app/quest_registration_server.py

RUN mkdir -p /data && chown 10001:10001 /data
USER 10001:10001

EXPOSE 16161
VOLUME ["/data"]

CMD ["python", "/app/quest_registration_server.py", "--host", "0.0.0.0", "--port", "16161", "--database", "/data/characters.sqlite3", "--apply"]
