"""Placeholder API.

Ovo je minimalna aplikacija da pipeline od prvog dana ima što buildati i testirati.
Zamijeni je svojom aplikacijom (ili je proširi) do 3. tjedna.
"""

import json
import os
import socket
from datetime import datetime, timezone

import redis
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import DateTime, String, Text, create_engine, or_, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

app = FastAPI(title="praktikum-api")

APP_VERSION = os.getenv("APP_VERSION", "dev")

DATABASE_URL = os.getenv("DATABASE_URL") or (
	f"postgresql+psycopg://{os.getenv('POSTGRES_USER','')}:{os.getenv('POSTGRES_PASSWORD', '')}"
	f"@{os.getenv('POSTGRES_HOST', 'localhost')}:{os.getenv('POSTGRES_PORT', '5432')}"
	f"/{os.getenv('POSTGRES_DB', '')}"
)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_TTL_SECONDS = 60

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)

class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


Base.metadata.create_all(engine)

class DocumentIn(BaseModel):
    title: str
    content: str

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


@app.post("/documents", status_code=201)
def create_document(doc: DocumentIn) -> dict:
    with Session(engine) as session:
        document = Document(title=doc.title, content=doc.content)
        session.add(document)
        session.commit()
        return {"id": document.id, "title": document.title}


@app.get("/documents/{document_id}")
def get_document(document_id: int) -> dict:
    with Session(engine) as session:
        document = session.get(Document, document_id)
        if document is None:
            raise HTTPException(status_code=404, detail="Dokument ne postoji")
        return {
            "id": document.id,
            "title": document.title,
            "content": document.content,
            "created_at": document.created_at.isoformat(),
        }


@app.get("/search")
def search(q: str) -> dict:
    cache_key = f"search:{q}"

    try:
        cached = redis_client.get(cache_key)
    except redis.RedisError:
        cached = None

    if cached is not None:
        result = json.loads(cached)
        result["cached"] = True
        return result

    pattern = f"%{q}%"
    with Session(engine) as session:
        documents = session.scalars(
            select(Document)
            .where(or_(Document.title.ilike(pattern), Document.content.ilike(pattern)))
            .order_by(Document.id)
            .limit(20)
        ).all()
        results = [{"id": d.id, "title": d.title} for d in documents]

    result = {"query": q, "count": len(results), "results": results, "cached": False}
    try:
        redis_client.set(cache_key, json.dumps(result), ex=CACHE_TTL_SECONDS)
    except redis.RedisError:
        pass
    return result


