#!/usr/bin/env bash
# backup docs/ u backups/ kao .tar.gz sa datumom u imenu,
# brise backupove starije od 7 dana
# pokretanje: ./scripts/backup.sh (iz roota repoa)
set -euo pipefail

SOURCE_DIR="docs"
BACKUP_DIR="backups"
KEEP_DAYS=7

if [ ! -d "$SOURCE_DIR" ]; then 
	echo "GRESKA: mapa '$SOURCE_DIR' ne postoji" >&2
	exit 1
fi

echo "backup pokrenut... $SOURCE_DIR -> $BACKUP_DIR"

mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y-%m-%d_%H%M%S)
ARCHIVE="$BACKUP_DIR/$SOURCE_DIR-$TIMESTAMP.tar.gz"
tar -czf "$ARCHIVE" "$SOURCE_DIR"

find "$BACKUP_DIR" -name "*.tar.gz" -mtime +"$KEEP_DAYS" -delete

echo "Gotovo: $ARCHIVE"
