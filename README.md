# Praktikum — DevOps i infrastruktura · projekt

Ovo je tvoj osobni repozitorij za cijeli semestar. Sve vježbe i projekt nadograđuju **isti repo**: počinješ s malom aplikacijom, a završavaš s potpuno automatiziranim deploymentom na Kubernetes, s monitoringom i security provjerama.

> **Aplikacija nije predmet ocjene — infrastruktura jest.** Kod aplikacije smije biti jednostavan ili generiran uz AI. Boduju se Dockerfile, pipeline, deployment, monitoring i sigurnost.

---

## Sadržaj

**Kreni ovdje**

1. [Što se od tebe očekuje](docs/ocekivanja.md) — **pročitaj cijelo prije prvog termina.** Predaja, bodovanje, pravila za AI, kako postaviti pitanje, česta pitanja.
2. [Hodogram](docs/hodogram.md) — cijeli semestar i tjedni postupak predaje u dijagramima, s objašnjenjem.
3. [Brzi start](#brzi-start) — postavi repo i okruženje (1. tjedan).

**O kolegiju**

| Dokument | Kad ti treba |
| --- | --- |
| [Plan vježbi](docs/plan-vjezbi.md) | svaki tjedan — tema, zadatak i rok |
| [Silabus](docs/silabus.md) | službeni opis kolegija: ishodi, bodovanje, uvjeti za prolaz, literatura |
| [Popis projekata](docs/popis-projekata.md) | 1.–2. tjedan — odabir aplikacije |

**Upute i alati**

| Dokument | Kad ti treba |
| --- | --- |
| [GitHub Education](docs/github-education.md) | prije prvog termina |
| [Git šalabahter](docs/git-cheatsheet.md) | stalno — sve git i GitHub naredbe |
| [kind cluster](kind/README.md) | 1. tjedan i od 10. tjedna |
| Lekcije po tjednima | [2. tjedan](docs/week-02-healthcheck.md) · ostale stižu tijekom semestra ([popis](docs/README.md#lekcije-po-tjednima)) |

**Ti ispunjavaš**

| Što | Kada |
| --- | --- |
| [Moj projekt](#moj-projekt) | 1. tjedan |
| [Checklist projekta](#checklist-projekta) | kako napreduješ; ocjenjuje se na checkpointima |
| [AI log](docs/ai-log.md) | cijeli semestar |
| [Postmortem](docs/postmortem.md) | 14. tjedan |

**U ovom README-u:** [Brzi start](#brzi-start) · [Struktura](#struktura) · [Pravila rada](#pravila-rada) · [Checklist projekta](#checklist-projekta) · [Moj projekt](#moj-projekt)

---

## Brzi start

Potrebno: Git, Docker Desktop, kubectl, kind, Helm, Argo CD CLI, Ansible, Trivy i Python 3.12. Na Windowsu sve radiš **unutar WSL2** (Ubuntu), a Docker Desktop mora imati uključenu WSL integraciju. Upute za instalaciju su u materijalima kolegija.

1. Napravi svoj repo iz ovog predloška (`Use this template` → **Private**) i dodaj nastavnika kao collaboratora.
2. Kloniraj ga i provjeri okruženje:

```bash
make check        # jesu li svi alati instalirani
make cluster-up   # podigni lokalni kind cluster
make cluster-down # ugasi ga kad završiš
```

3. Python okruženje za placeholder API (2. tjedan):

```bash
make install                # jednom: .venv + ovisnosti
source .venv/bin/activate   # u svakom novom terminalu
make run                    # API na http://localhost:8000
curl localhost:8000/health  # u drugom terminalu
```

---

## Struktura

Svaka mapa ima svoj `README.md` sa svrhom i uputama.

| Mapa | Što ide unutra | Tjedan |
| --- | --- | --- |
| [`app/`](app/README.md) | tvoja multi-service aplikacija (placeholder API možeš zamijeniti) | 1–3 |
| `app/Dockerfile`, `compose.yaml` | kontejnerizacija | 4–5 |
| `.github/workflows/` | CI/CD pipeline | 6–7 |
| [`infra/ansible/`](infra/ansible/README.md) | configuration management | 9 |
| [`k8s/`](k8s/README.md) | Kubernetes manifesti | 10 |
| [`helm/`](helm/README.md) | Helm chart aplikacije | 8/11 |
| [`argocd/`](argocd/README.md) | Argo CD `Application` za GitOps | 11 |
| [`monitoring/`](monitoring/README.md) | Prometheus pravila, Grafana dashboard | 12 |
| [`docs/`](docs/README.md) | informacije o kolegiju, lekcije, AI log, postmortem | cijeli semestar |
| [`kind/`](kind/README.md) | konfiguracija lokalnog clustera | 1 |
| `scripts/` | pomoćne skripte | — |

---

## Pravila rada

- **Svaki lab zadatak = jedan pull request** s labelom `lab-XX` (npr. `lab-06`). Ne mergeaj sam na `main` bez PR-a.
- Poruke commitova piši po [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `ci:`, `docs:`, `chore:`…
- **Checkpointi** su git tagovi: `checkpoint-1` (7. tjedan) i `checkpoint-2` (13. tjedan). Ocjenjuje se stanje taga u trenutku roka.
- **Nikad ne commitaj secrete** (lozinke, tokene, `.env`). Koristi GitHub Secrets i Kubernetes Secrets.
- **AI alati su dopušteni** — ali svaki put dopiši zapis u [`docs/ai-log.md`](docs/ai-log.md). Na obrani moraš objasniti svaku liniju koju si predao.

---

## Checklist projekta

Kopiraj u issue ili ga ažuriraj ovdje kako napreduješ.

### Checkpoint 1 (7. tjedan)
- [ ] Aplikacija s tri komponente: API + baza + Redis, `/health` provjerava obje veze
- [ ] `Dockerfile` s multi-stage buildom, image manji od 300 MB
- [ ] `compose.yaml` — cijeli stack se diže s `docker compose up`
- [ ] CI pipeline: lint + testovi + build imagea na svaki PR
- [ ] Push imagea u GHCR na merge u `main`
- [ ] Branch protection na `main` (obavezan PR + zeleni CI)

### Checkpoint 2 (13. tjedan)
- [ ] Ansible playbook koji priprema okruženje
- [ ] Aplikacija radi na kind clusteru (Deployments, Services, ConfigMaps, Secrets)
- [ ] Helm chart s `values.yaml` za barem dva okruženja
- [ ] Argo CD sinkronizira cluster iz ovog repozitorija (GitOps)
- [ ] Prometheus metrike + Grafana dashboard + barem jedan alert
- [ ] Trivy image scanning i secret scanning u pipelineu

### Završna predaja (15. tjedan)
- [ ] Postmortem simuliranog incidenta u [`docs/postmortem.md`](docs/postmortem.md)
- [ ] Ažuriran [`docs/ai-log.md`](docs/ai-log.md)
- [ ] Ovaj README opisuje kako pokrenuti projekt od nule
- [ ] Demo pipelinea pripremljen za obranu

---

## Moj projekt

- **Ime i prezime:** Alma Reka
- **Aplikacija:** Pretrazivac dokumenata - upload tekstualnih dokumenata i pretraga po sadrzaju
- **Komponente:** API, PostgreSQL, Redis (cache rezultata pretrage). Nakon checkpointa 1: MinIO, Kafka + worker, Elasticsearch, React FE + shadcn library
- **Stack (jezik, baza…):** py 3.12 + FastAPI, PostgreSQL 16, Redis 7


### Pokretanje (Docker Compose)

```bash
cp .env.example .env                    # po zelji promijeni lozinku u .env
docker compose up -d --build --wait     # API na http://localhost:8000, Swagger na /docs
docker compose ps                       # api, pg i redis moraju biti (healthy)
docker compose logs -f api              # logovi API-ja
docker compose down                     # ugasi stack (podaci ostaju u volumenu pgdata)
```

`docker compose down -v` brise i volumen, tj. sve podatke u bazi. Postgres cita `POSTGRES_USER` i `POSTGRES_PASSWORD` samo kad je volumen prazan — ako promijenis lozinku u `.env`, moras obrisati volumen.

### Razvoj bez Dockera za API

```bash
make install                    # jednom: .venv + ovisnosti
source .venv/bin/activate       # u svakom novom terminalu
docker compose up -d pg redis   # samo baza i Redis
make run                        # API s --reload na http://localhost:8000
make test                       # testovi (SQLite + fakeredis, ne trebaju Docker)
make lint
```

### Docker image

```bash
docker build -t praktikum-api app/
docker image ls praktikum-api          # < 300 MB
docker run --rm praktikum-api whoami   # app (ne root)
```

Multi-stage build: `builder` instalira ovisnosti u venv (`/opt/venv`), runtime image dobiva samo gotov venv i `main.py` i radi kao korisnik `app`.

Multistage build: builder instalira ovisnosti u venv, runtime image dobiva samo gotov venv i main.py i radi kao korisnik app


### Endpointi

| Metoda | Putanja | Sto radi |
| --- | --- | --- |
| GET | `/health` | provjerava PostgreSQL i Redis; `503` ako nesto ne radi |
| POST | `/documents` | sprema dokument (`title`, `content`) |
| GET | `/documents/{id}` | vraca dokument ili `404` |
| GET | `/search?q=...` | pretraga po naslovu i sadrzaju; rezultat se cachea u Redisu 60 s; ako Redis ne radi, pretrazuje bazu direktno |

### Image u registryju

Na svaki merge u `main` CI pusha image u GHCR: `ghcr.io/puffidy/praktikum-reka` (tagovi `latest` i `sha-<commit>`). Paket je privatan.

    docker pull --platform linux/amd64 ghcr.io/puffidy/praktikum-reka:latest

(`--platform` je potreban na Apple Silicon Macu jer CI builda samo amd64.)

