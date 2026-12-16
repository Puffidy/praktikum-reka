# infra/ansible/

Ansible playbookovi koji pripremaju tri „servera” za Zbirku recepata: `web1` i `web2` (nginx) i `db1` (PostgreSQL + Redis). Serveri su čisti Ubuntu 24.04 u Docker kontejnerima, a Ansible se na njih spaja SSH-om kao na prave VM-ove.

Svi playbookovi su **idempotentni**: drugo pokretanje daje `changed=0`.

```bash
make server-up                    # iz korijena repoa: web1, web2, db1 (SSH 2221-2223), novi ključ u .ssh/
cd infra/ansible
ansible all -m ping               # Ansible se može spojiti na sva tri
ansible-playbook site.yml         # sve: 01, 02, 03 redom
ansible-playbook site.yml         # drugi put: changed=0 svugdje
curl localhost:8081/health        # web1
curl localhost:8082/              # web2 — ista stranica, druga boja naslova
make -C ../.. server-down         # obriši servere i kreni od nule
```

Pojedinačno: `ansible-playbook 01-common.yml`, `02-web.yml`, `03-db.yml`.

## Datoteke

| Datoteka | Što je |
| --- | --- |
| `server/` | Dockerfile „servera”: Ubuntu 24.04 + SSH + Python + korisnik `deploy` sa sudom; javni ključ stiže pri pokretanju |
| `ansible.cfg` | inventory i postavke kad se radi iz ove mape |
| `inventory.ini` | grupe `web` (web1, web2) i `db` (db1), SSH portovi, host var `naslov_boja` |
| `group_vars/all.yml` | varijable za sve servere: ime aplikacije, korisnik, vremenska zona, zajednički paketi |
| `group_vars/db.yml` | varijable samo za `db`: baza, korisnik, lozinka (samo za vježbe), postavke Redisa |
| `01-common.yml` | `hosts: all` — paketi (`apt`), vremenska zona (`file` link), sistemski korisnik (`user`), mapa (`file`), motd (`template`) |
| `02-web.yml` | `hosts: web` — nginx (`apt`, `service`), stranica i konfiguracija iz templatea, **handler** `Reload nginx`, provjera `/health` (`uri`) |
| `03-db.yml` | `hosts: db` — PostgreSQL i Redis (`apt`, `service`), korisnik i baza (`community.postgresql`), `lineinfile` u `postgresql.conf` s **handlerom** `Restart PostgreSQL`, postavke Redisa u petlji |
| `site.yml` | `import_playbook` 01–03 redom |
| `templates/` | `motd.j2`, `index.html.j2` (petlja po endpointima, host var za boju), `nginx-site.conf.j2` |
| `.ssh/` | SSH ključ iz `make server-up`; **nije u gitu** (`.gitignore`) |

## Na što paziti

- **Handler** se izvrši samo kad je task koji ga zove (`notify`) bio `changed`, i to jednom, na kraju playa. Zato drugo pokretanje ne reloada nginx.
- **`cache_valid_time: 3600`** na `apt`: bez njega `update_cache` osvježi listu paketa svaki put i task je uvijek `changed`.
- **`become_user: postgres`** traži paket `acl` na serveru — bez njega Ansible ne može dati privremene datoteke neprivilegiranom korisniku (`chmod: invalid mode: 'A+user:postgres:rx:allow'`).
- **Redis bez restarta:** u kontejneru (bez systemd-a) init skripta ne prepozna Redis jer je `/usr/bin/redis-server` symlink na `redis-check-rdb`, pa `restart` ne ugasi stari proces. Postavke se zato upisuju u `redis.conf` (za buduće pokretanje) i odmah postavljaju na živom Redisu modulom `community.general.redis` (`CONFIG SET`). `maxmemory` je u bajtovima jer ga Redis tako vraća — s `64mb` bi task svaki put bio `changed`.
- **Lozinka baze** je u `group_vars/db.yml` samo zato što su ovo lokalni serveri za vježbu. Na pravom serveru ide u `ansible-vault`.
