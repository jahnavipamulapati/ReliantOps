#!/usr/bin/env bash
# Restore a backup into a throwaway PostgreSQL container and report what it holds.
# The container has no network, no published ports and no volume. At the end this script
# removes only the container it created (unique name); pass --keep to keep it.
# Needs the postgres image locally (it never pulls). Does not touch the live database.
# Usage: scripts/restore-check.sh <dump> <roles.sql> [--keep]
set -euo pipefail

DUMP="${1:?usage: restore-check.sh <dump> <roles.sql> [--keep]}"
ROLES="${2:?usage: restore-check.sh <dump> <roles.sql> [--keep]}"
KEEP="${3:-}"
IMAGE="${PG_IMAGE:-postgres:16.16@sha256:3950ad7c3148ca2175ef1b6c36c9efbf78957ae8fbe8b3a5d7c35af50500382f}"
DB="${RESTORE_DB:-reliantops_db}"
OWNER="${RESTORE_OWNER:-reliantops_user}"
NAME="restore-check-$(date -u +%H%M%S)-$$"

cleanup() {
  if [ "$KEEP" = "--keep" ]; then
    echo "kept container: $NAME"
  else
    docker rm -f "$NAME" > /dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

docker run -d --name "$NAME" --pull never --network none \
  --tmpfs /var/lib/postgresql/data:rw,size=256m \
  -e POSTGRES_HOST_AUTH_METHOD=trust "$IMAGE" > /dev/null

# The image starts a temporary server, then restarts: wait for the second "ready" message.
for _ in $(seq 1 30); do
  [ "$(docker logs "$NAME" 2>&1 | grep -c 'ready to accept connections')" -ge 2 ] && break
  sleep 2
done
docker exec "$NAME" pg_isready -U postgres -q

docker exec -i "$NAME" psql -U postgres -v ON_ERROR_STOP=1 -q < "$ROLES"
START="$(date +%s.%N)"
docker exec "$NAME" createdb -U postgres -O "$OWNER" "$DB"
docker exec -i "$NAME" pg_restore -U postgres -d "$DB" --exit-on-error < "$DUMP"
END="$(date +%s.%N)"
echo "restore seconds (create db plus restore): $(python3 -c "print(round($END-$START,2))")"

echo "exact row counts per table:"
docker exec "$NAME" psql -U postgres -d "$DB" -At -F ' rows: ' -c "select table_name, (xpath('/row/c/text()', query_to_xml(format('select count(*) as c from %I.%I', table_schema, table_name), false, true, '')))[1]::text from information_schema.tables where table_schema = 'public' and table_type = 'BASE TABLE' order by table_name"
docker exec "$NAME" psql -U postgres -d "$DB" -At -c "select 'alembic revision: ' || version_num from alembic_version" || true
