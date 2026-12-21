"""Placeholder API.

Ovo je minimalna aplikacija da pipeline od prvog dana ima što buildati i testirati.
Zamijeni je svojom aplikacijom (ili je proširi) do 3. tjedna.
"""

import os
import socket

import redis
from fastapi import FastAPI, Response
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = FastAPI(title="praktikum-api")

APP_VERSION = os.getenv("APP_VERSION", "dev")

DATABASE_URL = os.getenv("DATABASE_URL") or (
	f"postgresql+psycopg://{os.getenv('POSTGRES_USER','')}:{os.getenv('POSTGRES_PASSWORD', '')}"
	f"@{os.getenv('POSTGRES_HOST', 'localhost')}:{os.getenv('POSTGRES_PORT', '5432')}"
	f"/{os.getenv('POSTGRES_DB', '')}"
)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)

@app.get("/")
def root() -> dict:
    return {"message": "Pozdrav iz praktikuma!", "version": APP_VERSION}


@app.get("/health")
def health(response: Response) -> dict:
    """Provjerava vezu prema bazi i Redisu. Vraca 503 ako nesto ne radi."""
    checks = {}

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except SQLAlchemyError:
        checks["database"] = "error"

    try:
        redis_client.ping()
        checks["redis"] = "ok"
    except redis.RedisError:
        checks["redis"] = "error"

    healthy = all(value == "ok" for value in checks.values())
    if not healthy:
        response.status_code = 503

    return {"status": "ok" if healthy else "error", "checks": checks, "host": socket.gethostname()}
