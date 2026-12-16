"""Zbirka recepata.

Tri komponente: ovaj API, PostgreSQL (recepti) i Redis (cache recepata i brojač pregleda).
Sva konfiguracija dolazi iz varijabli okruženja (vidi .env.example).
"""

import json
import os
import socket
from contextlib import asynccontextmanager

import redis
from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy import (
    Column,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    delete,
    insert,
    select,
    text,
    update,
)
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

APP_VERSION = os.getenv("APP_VERSION", "dev")
CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))  # sekunde koliko recept ostaje u Redisu
VIEWS_KEY = "recipes:views"  # sorted set: član = id recepta, score = broj pregleda

# --- PostgreSQL -------------------------------------------------------------
DATABASE_URL = URL.create(
    "postgresql+psycopg",
    username=os.getenv("POSTGRES_USER", "app"),
    password=os.getenv("POSTGRES_PASSWORD", ""),
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.getenv("POSTGRES_DB", "app"),
    query={"connect_timeout": "2"},  # da /health ne visi kad baza ne odgovara
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

metadata = MetaData()
recipes = Table(
    "recipes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(200), nullable=False),
    # Sastojci kao tekst, jedan po retku, malim slovima — pretraga je običan ILIKE.
    Column("ingredients", Text, nullable=False),
    Column("instructions", Text, nullable=False),
)

# --- Redis ------------------------------------------------------------------
cache = redis.Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    socket_timeout=1,
    socket_connect_timeout=1,
    decode_responses=True,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tablica se napravi pri pokretanju; ako baza ne radi, API se ni ne digne.
    metadata.create_all(engine)
    yield


app = FastAPI(title="zbirka-recepata", lifespan=lifespan)


class RecipeIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    ingredients: list[str] = Field(min_length=1)
    instructions: str = Field(min_length=1)


def to_dict(row) -> dict:
    return {
        "id": row.id,
        "name": row.name,
        "ingredients": row.ingredients.split("\n"),
        "instructions": row.instructions,
    }


def values_from(recipe: RecipeIn) -> dict:
    ingredients = [i.strip().lower() for i in recipe.ingredients if i.strip()]
    if not ingredients:
        raise HTTPException(status_code=422, detail="Recept mora imati barem jedan sastojak")
    return {
        "name": recipe.name.strip(),
        "ingredients": "\n".join(ingredients),
        "instructions": recipe.instructions.strip(),
    }


def cache_key(recipe_id: int) -> str:
    return f"recipe:{recipe_id}"


def forget(recipe_id: int) -> None:
    """Izbaci recept iz cachea nakon izmjene. Ako Redis ne radi, TTL ga ionako počisti."""
    try:
        cache.delete(cache_key(recipe_id))
    except redis.RedisError:
        pass


@app.get("/")
def root() -> dict:
    return {"message": "Zbirka recepata", "version": APP_VERSION}


@app.get("/health")
def health(response: Response) -> dict:
    """Zdrav sam samo ako rade i baza i Redis. Inače 503."""
    checks = {}
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except SQLAlchemyError:
        checks["postgres"] = "fail"
    try:
        cache.ping()
        checks["redis"] = "ok"
    except redis.RedisError:
        checks["redis"] = "fail"

    healthy = all(v == "ok" for v in checks.values())
    if not healthy:
        response.status_code = 503
    return {"status": "ok" if healthy else "fail", "host": socket.gethostname(), "checks": checks}


@app.post("/recipes", status_code=201)
def create_recipe(recipe: RecipeIn) -> dict:
    with engine.begin() as conn:
        row = conn.execute(insert(recipes).values(**values_from(recipe)).returning(recipes)).one()
    return to_dict(row)


@app.get("/recipes")
def list_recipes(ingredient: str | None = None) -> list[dict]:
    """Svi recepti, ili samo oni koji sadrže zadani sastojak (?ingredient=jaja)."""
    query = select(recipes).order_by(recipes.c.id)
    if ingredient:
        query = query.where(recipes.c.ingredients.ilike(f"%{ingredient.strip().lower()}%"))
    with engine.connect() as conn:
        return [to_dict(row) for row in conn.execute(query)]


# Mora biti PRIJE /recipes/{recipe_id}, inače FastAPI "popular" pokuša pročitati kao id.
@app.get("/recipes/popular")
def popular(limit: int = Query(5, ge=1, le=50)) -> list[dict]:
    """Najgledaniji recepti prema brojaču pregleda u Redisu."""
    try:
        top = cache.zrevrange(VIEWS_KEY, 0, limit - 1, withscores=True)
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Brojač pregleda trenutno nije dostupan")
    if not top:
        return []
    views = {int(member): int(score) for member, score in top}
    with engine.connect() as conn:
        query = select(recipes).where(recipes.c.id.in_(views))
        rows = {row.id: row for row in conn.execute(query)}
    # Redoslijed iz Redisa (dict ga čuva); recept obrisan u međuvremenu preskačemo.
    return [{**to_dict(rows[i]), "views": n} for i, n in views.items() if i in rows]


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int, response: Response) -> dict:
    # 1. Cache. Ako Redis ne radi, ne rušimo se nego idemo ravno u bazu.
    try:
        cached = cache.get(cache_key(recipe_id))
    except redis.RedisError:
        cached = None

    if cached is not None:
        recipe = json.loads(cached)
        response.headers["X-Cache"] = "HIT"
    else:
        # 2. Baza.
        with engine.connect() as conn:
            row = conn.execute(select(recipes).where(recipes.c.id == recipe_id)).first()
        if row is None:
            raise HTTPException(status_code=404, detail="Recept ne postoji")
        recipe = to_dict(row)
        response.headers["X-Cache"] = "MISS"
        try:
            cache.set(cache_key(recipe_id), json.dumps(recipe), ex=CACHE_TTL)
        except redis.RedisError:
            pass

    try:
        cache.zincrby(VIEWS_KEY, 1, str(recipe_id))
    except redis.RedisError:
        pass  # pregled se ne broji, ali recept se i dalje vraća
    return recipe


@app.put("/recipes/{recipe_id}")
def update_recipe(recipe_id: int, recipe: RecipeIn) -> dict:
    with engine.begin() as conn:
        row = conn.execute(
            update(recipes)
            .where(recipes.c.id == recipe_id)
            .values(**values_from(recipe))
            .returning(recipes)
        ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Recept ne postoji")
    forget(recipe_id)
    return to_dict(row)


@app.delete("/recipes/{recipe_id}", status_code=204)
def delete_recipe(recipe_id: int) -> None:
    with engine.begin() as conn:
        deleted = conn.execute(delete(recipes).where(recipes.c.id == recipe_id)).rowcount
    if not deleted:
        raise HTTPException(status_code=404, detail="Recept ne postoji")
    forget(recipe_id)
    try:
        cache.zrem(VIEWS_KEY, str(recipe_id))
    except redis.RedisError:
        pass
