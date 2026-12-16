#!/usr/bin/env bash
# Backup mape u .tar.gz s datumom u imenu i brisanje backupa starijih od KEEP_DAYS dana.
#
# Pokretanje:  ./scripts/backup.sh [IZVOR] [ODREDIŠTE]
#              ./scripts/backup.sh                    # docs/ -> ~/backups/praktikum
#              KEEP_DAYS=3 ./scripts/backup.sh app /tmp/backups
# Cron:        0 2 * * * /home/<user>/praktikum-reka/scripts/backup.sh
# Exit code:   0 = backup napravljen, 1 = greška (poruka ide na stderr)
set -euo pipefail

cd "$(dirname "$0")/.."   # relativne putanje vrijede od korijena repoa, i iz crona

SRC="${1:-docs}"
DEST="${2:-$HOME/backups/praktikum}"
KEEP_DAYS="${KEEP_DAYS:-7}"

die() {
  echo "backup: $*" >&2
  exit 1
}

[[ -d "$SRC" ]] || die "izvor '$SRC' ne postoji ili nije mapa"
[[ "$KEEP_DAYS" =~ ^[0-9]+$ ]] || die "KEEP_DAYS mora biti broj, a ne '$KEEP_DAYS'"
mkdir -p "$DEST" || die "ne mogu napraviti odredište '$DEST'"

name="$(basename "$(cd "$SRC" && pwd)")"
# Sekunde u imenu: dva pokretanja zaredom ne gaze jedno drugo.
archive="$DEST/${name}-$(date '+%Y%m%d-%H%M%S').tar.gz"

# Prvo u privremenu datoteku: prekinut backup ne ostavlja pola arhive pod pravim imenom.
tmp="$archive.part"
trap 'rm -f "$tmp"' EXIT
tar -czf "$tmp" -C "$(dirname "$SRC")" "$(basename "$SRC")" || die "tar nije uspio za '$SRC'"
mv "$tmp" "$archive"

# Rotacija: brišemo samo naše arhive ove mape, ništa drugo u odredištu.
deleted=$(find "$DEST" -maxdepth 1 -type f -name "${name}-*.tar.gz" -mtime +"$KEEP_DAYS" -print -delete | wc -l)

echo "$(date '+%F %T') backup OK: $archive ($(du -h "$archive" | awk '{print $1}')), obrisano starih: ${deleted// /}"
