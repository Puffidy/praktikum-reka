#!/usr/bin/env bash
# Provjerava sve servise iz compose.yaml i zapisuje rezultat u log.
# Pokretanje:  ./scripts/healthcheck.sh
# Cron:        */5 * * * * /home/<user>/praktikum-reka/scripts/healthcheck.sh
# Exit code:   0 = svi servisi rade, 1 = barem jedan ne radi
set -euo pipefail

# Novi servis = novi red: ime=URL (provjerava curl) ili ime=naredba (gleda se exit code).
CHECKS=(
  "api=http://localhost:8000/health"
  "db=docker compose exec -T db pg_isready -h 127.0.0.1 -q"
  "cache=docker compose exec -T cache redis-cli ping"
)
LOG="${LOG:-$HOME/healthcheck.log}"

cd "$(dirname "$0")/.."   # docker compose traži compose.yaml; cron ne kreće iz repoa

failed=0
for entry in "${CHECKS[@]}"; do
  name="${entry%%=*}"
  check="${entry#*=}"
  if [[ $check == http* ]]; then
    check="curl -fsS --max-time 3 $check"   # -f: 503 je greška, ne uspjeh
  fi
  if bash -c "$check" >/dev/null 2>&1; then
    status=OK
  else
    status=FAIL
    failed=$((failed + 1))
  fi
  echo "$(date '+%F %T') $name $status" | tee -a "$LOG"
done

if (( failed > 0 )); then
  echo "healthcheck: $failed servis(a) ne radi" >&2
  exit 1
fi
