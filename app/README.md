# app/ — Zbirka recepata

FastAPI servis za recepte. Tri komponente:

| Komponenta | Uloga |
| --- | --- |
| API (`main.py`) | CRUD recepata, pretraga po sastojku, najpopularniji recepti |
| PostgreSQL | trajna pohrana recepata (tablica `recipes`, napravi se pri pokretanju) |
| Redis | cache pojedinog recepta (`recipe:<id>`, TTL `CACHE_TTL`) i brojač pregleda (sorted set `recipes:views`) |

## Endpointi

| Metoda i putanja | Što radi |
| --- | --- |
| `GET /` | poruka i verzija (`APP_VERSION`) |
| `GET /health` | `200` ako rade baza i Redis, inače `503` s popisom što ne radi |
| `POST /recipes` | novi recept: `{"name", "ingredients": [...], "instructions"}` |
| `GET /recipes?ingredient=jaja` | svi recepti, ili samo oni s tim sastojkom |
| `GET /recipes/popular?limit=5` | najgledaniji recepti s brojem pregleda |
| `GET /recipes/{id}` | jedan recept; svaki poziv broji pregled; zaglavlje `X-Cache: HIT/MISS` |
| `PUT /recipes/{id}` | izmjena recepta (briše ga iz cachea) |
| `DELETE /recipes/{id}` | brisanje recepta (i iz cachea i iz brojača) |

Interaktivna dokumentacija: <http://localhost:8000/docs>.

## Kako radi cache

1. `GET /recipes/{id}` prvo pita Redis. Ako je recept tamo → `X-Cache: HIT`.
2. Ako nije, čita bazu, sprema JSON u Redis na `CACHE_TTL` sekundi → `X-Cache: MISS`.
3. `PUT` i `DELETE` brišu ključ iz Redisa, pa sljedeće čitanje uvijek vidi novo stanje.
4. Ako Redis ne radi, recepti se i dalje čitaju iz baze; samo `/recipes/popular` vraća `503`, a `/health` javlja `redis: fail`.

## Pokretanje bez Dockera za API

```bash
cp .env.example .env
docker run -d --name pg --env-file .env -p 5432:5432 postgres:16
docker run -d --name redis -p 6379:6379 redis:7
until docker exec pg pg_isready -h 127.0.0.1 -U app; do sleep 1; done

make install && source .venv/bin/activate
set -a && source .env && set +a
make run
```

```bash
curl localhost:8000/health
curl -X POST localhost:8000/recipes -H 'content-type: application/json' \
  -d '{"name":"Omlet","ingredients":["jaja","sir"],"instructions":"Ispeći."}'
curl -i localhost:8000/recipes/1            # X-Cache: MISS, pa HIT
curl -G localhost:8000/recipes --data-urlencode 'ingredient=jaja'
curl localhost:8000/recipes/popular
```

## Testovi

`make test` — testovi ne trebaju pravu bazu ni Redis: `tests/conftest.py` podmeće SQLite u memoriji i `fakeredis`.
