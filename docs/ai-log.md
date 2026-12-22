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
