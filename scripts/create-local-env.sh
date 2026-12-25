#!/usr/bin/env bash
# Create the local settings files for Docker Compose with new random passwords.
# It never overwrites a file and never prints a password. The files are ignored by Git.
# Usage (from the project root): bash scripts/create-local-env.sh
set -euo pipefail
cd "$(dirname "$0")/.."

for f in .env .env.api .env.docker; do
  if [ -e "$f" ]; then
    echo "ABORT: $f already exists; nothing was changed" >&2
    exit 1
  fi
done

umask 077
DB_PASSWORD="$(openssl rand -hex 24)"
GRAFANA_PASSWORD="$(openssl rand -hex 24)"

printf 'GRAFANA_ADMIN_PASSWORD=%s\n' "$GRAFANA_PASSWORD" > .env
printf 'DATABASE_URL=postgresql+psycopg://reliantops_user:%s@db:5432/reliantops_db\n' "$DB_PASSWORD" > .env.api
printf 'POSTGRES_DB=reliantops_db\nPOSTGRES_USER=reliantops_user\nPOSTGRES_PASSWORD=%s\n' "$DB_PASSWORD" > .env.docker
echo "created .env, .env.api and .env.docker with random passwords"
