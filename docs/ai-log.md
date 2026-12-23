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

### 2026-12-20 · lab-01 · prvi lab

- **Alat:** (Claude)
- **Za što:** Pokazao smjernice za gdje poceti
- **Što je predložio:**
- **Što sam provjerio / ispravio:** `.venv/bin/python --version` → 3.12.16, `make test` prolazi
- **Što sam naučio:** lokalno okruženje i CI trebaju koristiti istu verziju Pythona

### 2026-12-21 · lab-02 · drugi lab, backup skripta

- **Alat:** (Claude)
- **Za što:** Bugovi
- **Što je predložio:** Objasnio mi je komande i pomogao kada sam zapela sa greskama
- **Što sam provjerio / ispravio:** Testirala sam svaki korak, kada mapa ne postoji i brisanje starih backupova laznom datotekom.
- **Što sam naučio:** Kako 'set -u' hvata typoe u varijablama, da su razmaci u bashu jako bitni i da se sa mkdir -p omogucuje da se skripta pokrene dva put bez greske

### 2026-12-22 · lab-03 · API + PostgreSQL + Redis

- **Alat:** (Claude)
- **Za što:** objasnjenje za spajanje fastAPI-ja na PostgreSQL i Redis, pomogao za dokumente i pretragu.
- **Što je predložio:** strukturu u koracima
- **Što sam provjerio / ispravio:** Testirala svaki korak sa curlom, cache. Namjerno sam slomila test samo da bi vidjela sta bi bilo.
- **Što sam naučio:** Sto je cache i TTL, cache hit/miss. Zasto testovi koriste SQLite i fakeredis, zasto DATABASE_URL mora biti postavljen prije importa aplikacije.

### 2026-12-22 · lab-04 · Dockerfile

- **Alat:** (Claude)
- **Za što:** objasnjenje Dockera (image, layer, multistage, nonroot) i Dockerfile za API
- **Što je predložio:** Dao mi je plan za korake, slozila sam se. Dockerfile sa dva stagea (najbolji predlozak je uninstall pip na kraju nakon logic operatora && da bi image bio ispod 300MB a bez toga je bio iznad 300MB)
- **Što sam provjerio / ispravio:** docker image ls manji je od 300MB, docker run --rm praktikum-api whoami -> app je pokrenula kontejner i provjerila health (screenshotovi). Imam puno typoa i pomogao mi je da ih ispravim
- **Što sam naučio:** razlika izmedju image/kontejner, zasto se requriements.txt kopira prije koda (cache layera), sto radi multi stage, zasto konejner ne smije raditi kao root i da localhost u kontejneru znaci sam kontejner.

### 2026-12-23 · lab-05 · Docker Compose

- **Alat:** (Claude)
- **Za što:** pomoc kad API kontejner nije htio krenuti
- **Što je predložio:** Da API ne krece prije pg i Redis
- **Što sam provjerio / ispravio:** password auth failed. Ne kuzim zasto i onda mi je claude prosao kroz projekt i uzrok je bio volumen 'praktikum-reka-pgdata' je ostao od ranijeg pokusaja sa starom lozinkom. a pg cita 'POSTGRES_PASSWORD' samo kad je volumen prazan. Rijesila sam se volumena sa docker compose down -v. Provjerila sam da li dokument ostaje nakon down + up (radi). Ako je redis down API je unhealthy.
- **Što sam naučio:** down cuva podatke down -v ih brise. pg postavlja usera i lozinku samo pri prvom pokretanju na praznom volumenu.

### 2026-12-23 · lab-06 · CI build Docker Image

- **Alat:** (Claude)
- **Za što:** dodavanje build job u GH Actions
- **Što je predložio:** Da slomim Dockerfile da bi provjerila kako radi
- **Što sam provjerio / ispravio:** Shvatila da CI ne krene dok ne otvorim PR jer se workflow pokrece samo na 'pull_request' i na push 'main'
- **Što sam naučio:** svaki job krece na praznom stroju (zato treba vlastiti checkout). 'needs' odreduje redoslijed jobova, verzije actions se pinaju ('@v4') i CI sada hvata i pokvaren Dockerfile, a ne samo pokvarene testove.

### 2026-12-23 · lab-07 · push image u GHCR

- **Alat:** (Claude)
- **Za što:** Pomoc sa razumijevanjem sto je GHCR - github container registry i kako funkcionira, pomoc sa kodom. Razumijevanje koda
- **Što je predložio:** login action samo na push, metadata action za taogve (sha + latest), 'push' samo kad nije PR, 'permissions: packages: write'
- **Što sam provjerio / ispravio:** Imala sam dva build joba u fileu, YAML provjera to nije uhvatila jer py tiho uzme zadnji kljuc. Obrisala stari job i stari TODO. Na PR je CI zelen i korak log in to GHCR je preskocen. Nakon merge push je pao s 'permission_denied: write_package'. Uzrok je bio stari javni pakeet od ranijeg pokusaja onda je javio 'unauthorized' jer je novi paket privatan, pa sam se prijavila sa 'gh auth token | docker login ghcr.io' zatim 'no matching manifest for linux/arm64' jer CI builda samo amd64 a moj mac je arm64. S '--platform linux/amd64' sam povukla image i provjerila da je revision label jednak merge commitu.
- **Što sam naučio:** 'GITHUB_TOKEN' je automatski i ne treba ga dodaati kao secret ali job mora dobiti 'packages: write'. Na PR se image samo builda a pusha tek na main. GHCR imena moraju biti sa malim slovima! prolazak provjere ne znaci da je file ispravan. 'docker run' koristi lokalnu kopiju imagea ako postoji, bez 'docker pull' ne dobijes novu verziju.
