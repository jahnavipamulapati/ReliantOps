#!/usr/bin/env bash
# Back up the Compose PostgreSQL database (custom-format dump) and its roles (no passwords).
# Credentials come from the running container's own environment; nothing secret is stored here.
# Usage: scripts/backup-postgres.sh [output_dir]   (default: ~/backups, created with mode 700)
# Backups contain data: keep them outside the repository and never commit them.
set -euo pipefail

DB_CONTAINER="${DB_CONTAINER:-reliantops-db-1}"
OUT_DIR="${1:-$HOME/backups}"
STAMP="$(date -u +%Y-%m-%dT%H%M%SZ)"
DUMP="$OUT_DIR/reliantops_db-$STAMP.dump"
ROLES="$OUT_DIR/globals-$STAMP.sql"

mkdir -p "$OUT_DIR"
chmod 700 "$OUT_DIR"

START="$(date +%s.%N)"
docker exec "$DB_CONTAINER" sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$DUMP.partial"
docker exec "$DB_CONTAINER" sh -c 'pg_dumpall -U "$POSTGRES_USER" --globals-only --no-role-passwords' > "$ROLES.partial"

# A dump that cannot be listed is not a usable backup.
docker exec -i "$DB_CONTAINER" pg_restore --list < "$DUMP.partial" > /dev/null
# The roles file must not contain password hashes.
if grep -qi password "$ROLES.partial"; then
  echo "ERROR: roles file mentions a password; refusing to keep it" >&2
  exit 1
fi

mv "$DUMP.partial" "$DUMP"
mv "$ROLES.partial" "$ROLES"
END="$(date +%s.%N)"

echo "backup seconds: $(python3 -c "print(round($END-$START,2))")"
ls -l "$DUMP" "$ROLES"
sha256sum "$DUMP" "$ROLES"
