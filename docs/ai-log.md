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

### 2026-12-16 · lab-02 · backup skripta

- **Alat:** Claude (Claude Code)
- **Za što:** bash skripta za backup mape s datumom u imenu i brisanjem backupa starijih od 7 dana.
- **Što je predložio:** `scripts/backup.sh` — `set -euo pipefail`, funkcija `die` za poruke na stderr, arhiva se prvo piše u `.part` pa preimenuje, rotacija s `find -mtime +N -delete` samo za arhive te mape.
- **Što sam provjerio / ispravio:** pokrenuo dvaput zaredom (oba exit 0), podmetnuo staru arhivu s `touch -t` i provjerio da je obrisana, provjerio exit 1 za nepostojeću mapu i neispravan `KEEP_DAYS`. Na macOS-u `du -h | cut -f1` ispisuje razmak ispred veličine, pa je zamijenjeno s `awk '{print $1}'`.
- **Što sam naučio:** `trap ... EXIT` za čišćenje privremenih datoteka i zašto se backup ne piše odmah pod konačnim imenom.
