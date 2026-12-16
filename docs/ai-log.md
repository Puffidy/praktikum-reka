# AI log

Za svako značajnije korištenje AI alata dodaj jedan zapis (najnoviji na vrh). Ne treba roman — tri do pet rečenica je dovoljno.

Ocjenjuje se **iskrenost i kritičnost**, ne koliko si AI koristio.

---

## Predložak

### YYYY-MM-DD · lab-XX · kratki naslov

- **Alat:** (npr. ChatGPT, Claude, Copilot, Cursor)
- **Za što:** što si tražio
- **Što je predložio:** ukratko ili poveznica na commit
- **Što sam provjerio / ispravio:** što nije radilo, što si promijenio, kako si testirao
- **Što sam naučio:**

---

## Zapisi

<!-- Tvoji zapisi ispod ove linije. -->

### 2026-12-16 · lab-08 · Ansible playbookovi

- **Alat:** Claude (Claude Code)
- **Za što:** inventory s grupama `web` i `db`, idempotentni playbookovi za nginx, PostgreSQL i Redis.
- **Što je predložio:** AI je napisao `server/` (po uzoru na oglednu aplikaciju), inventory, `group_vars`, tri playbooka sa `site.yml`, templateove i `make server-up` / `server-down`.
- **Što sam provjerio / ispravio:** nekoliko stvari nije radilo iz prve: `validate:` na templateu traži `%s` (a site konfiguracija se ionako ne može provjeriti sama) — maknut; `become_user: postgres` pada bez paketa `acl`; handler `Restart redis` je ostavljao prazan pidfile pa je „Redis radi” na drugom pokretanju uvijek bio `changed` — uzrok je init skripta u kontejneru (`/usr/bin/redis-server` je symlink na `redis-check-rdb`), pa se postavke Redisa sad postavljaju bez restarta (`community.general.redis`), a `maxmemory` u bajtovima. Na kraju: prvo pokretanje bez grešaka, drugo `changed=0` na sva tri servera, i za svaki playbook posebno.
- **Što sam naučio:** razlika između `ok` i `changed`, kad se handler izvrši, zašto `cache_valid_time` treba za idempotentnost, kako pročitati grešku modula i doći do pravog uzroka.

### 2026-12-16 · lab-07 · objava imagea u GHCR

- **Alat:** Claude (Claude Code)
- **Za što:** job `publish` koji na push u `main` objavi image u GHCR s tagovima SHA i `latest`.
- **Što je predložio:** AI je napisao job po uzoru na oglednu aplikaciju: `needs: build`, `if` samo za push na `main`, `permissions: packages: write`, `docker/metadata-action` za tagove, multi-arch build (amd64 + arm64), `APP_VERSION` = `github.sha`.
- **Što sam provjerio / ispravio:** na PR-u je `publish` skipped, nakon mergea zelen; `docker pull` + `curl /` pokazuje SHA zadnjeg commita na `main`. AI je u README prvo predložio `-e APP_VERSION=` da se poništi vrijednost iz `.env` — to bi postavilo praznu verziju, pa je `APP_VERSION` umjesto toga maknut iz `.env.example`.
- **Što sam naučio:** `GITHUB_TOKEN` i `permissions`, zašto se objavljuje samo s `main`, kako `--env-file` nadjačava `ENV` iz imagea.

### 2026-12-16 · lab-06 · CI s buildom imagea

- **Alat:** Claude (Claude Code)
- **Za što:** GitHub Actions workflow s jobovima `test` i `build`.
- **Što je predložio:** AI je napisao `.github/workflows/ci.yml` po uzoru na oglednu aplikaciju: `setup-python` s pip cacheom, `build` s `needs: test`, `docker/build-push-action` s `push: false` i `cache-from/to: type=gha`, `concurrency` i `permissions: contents: read`.
- **Što sam provjerio / ispravio:** namjerno slomljen test u pretrazi po sastojku → `test` crven, `build` preskočen (skipped) zbog `needs`; revert → oba zelena. U branch protection dodan `build` kao obavezan check uz `test`.
- **Što sam naučio:** kako pročitati log palog joba (`short test summary info`), zašto `needs` štedi vrijeme i ne builda image s pokvarenim kodom.

### 2026-12-16 · lab-05 · docker compose i healthcheck skripta

- **Alat:** Claude (Claude Code)
- **Za što:** `compose.yaml` za API, PostgreSQL i Redis te skripta koja provjerava sve servise.
- **Što je predložio:** AI je napisao `compose.yaml` (healthcheckovi, `depends_on` s `service_healthy`, volumen `pgdata`, port samo na API-ju), `scripts/healthcheck.sh` (curl za API, `docker compose exec` za bazu i Redis) i `make up` / `make down`.
- **Što sam provjerio / ispravio:** `docker compose down -v` pa `up -d --build --wait` od nule — sva tri servisa `healthy`; recept dodan prije `down` postoji i nakon `up`; skripta vraća exit 1 kad se zaustavi Redis (pada i API jer `/health` daje 503). `.env` nije u gitu.
- **Što sam naučio:** zašto `$$` u healthchecku (varijablu razvija shell u kontejneru, ne Compose), razlika između `down` i `down -v`.

### 2026-12-16 · lab-04 · Dockerfile

- **Alat:** Claude (Claude Code)
- **Za što:** multi-stage Dockerfile koji ne radi kao root i `.dockerignore`.
- **Što je predložio:** AI je napisao `app/Dockerfile` po uzoru na oglednu aplikaciju: builder faza s venvom u `/opt/venv`, runtime `python:3.12-slim`, korisnik `app`, `HEALTHCHECK` preko Pythona jer slim nema curl.
- **Što sam provjerio / ispravio:** usporedba s naivnim imageom (1,3 GB → 236 MB stvarnog sadržaja), `whoami` u kontejneru je `app`, u `/app` je samo `main.py`, kontejner na zajedničkoj mreži s postgresom i redisom je `healthy`. `GET /` pokazuje `dev` umjesto SHA jer `--env-file .env` nadjača `APP_VERSION` iz builda — zapisano u README.
- **Što sam naučio:** redoslijed slojeva i cache (`requirements.txt` prije koda), zašto `docker images` na Macu pokazuje veći broj od stvarnog sadržaja.

### 2026-12-16 · lab-03 · API za recepte (FastAPI + PostgreSQL + Redis)

- **Alat:** Claude (Claude Code)
- **Za što:** zamjena placeholder API-ja aplikacijom Zbirka recepata, `/health` koji provjerava bazu i Redis, testovi.
- **Što je predložio:** AI je napisao `app/main.py` (CRUD, pretraga po sastojku s `ILIKE`, cache recepta u Redisu s TTL-om, brojač pregleda u Redis sorted setu), testove sa SQLite + `fakeredis` i README. Struktura `/health` i `conftest.py` prati oglednu aplikaciju s vježbi.
- **Što sam provjerio / ispravio:** zajedno smo pokrenuli API na pravom PostgreSQL-u i Redisu (`docker run`), provjerili `X-Cache: MISS` pa `HIT`, i da `/health` vraća `503` kad se ugasi Redis ili baza. Pretraga s `?ingredient=brašno` u curlu ne radi bez `--data-urlencode` (dijakritici u URL-u). `/recipes/popular` mora biti definiran prije `/recipes/{recipe_id}`, inače se `popular` parsira kao id.
- **Što sam naučio:** cache-aside obrazac i invalidacija nakon `PUT`/`DELETE`; zašto aplikacija mora raditi i kad cache padne.

### 2026-12-16 · lab-02 · backup skripta

- **Alat:** Claude (Claude Code)
- **Za što:** bash skripta za backup mape s datumom u imenu i brisanjem backupa starijih od 7 dana.
- **Što je predložio:** `scripts/backup.sh` — `set -euo pipefail`, funkcija `die` za poruke na stderr, arhiva se prvo piše u `.part` pa preimenuje, rotacija s `find -mtime +N -delete` samo za arhive te mape.
- **Što sam provjerio / ispravio:** pokrenuo dvaput zaredom (oba exit 0), podmetnuo staru arhivu s `touch -t` i provjerio da je obrisana, provjerio exit 1 za nepostojeću mapu i neispravan `KEEP_DAYS`. Na macOS-u `du -h | cut -f1` ispisuje razmak ispred veličine, pa je zamijenjeno s `awk '{print $1}'`.
- **Što sam naučio:** `trap ... EXIT` za čišćenje privremenih datoteka i zašto se backup ne piše odmah pod konačnim imenom.
