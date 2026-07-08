#!/bin/bash
# Local (dev + test) bootstrap.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -f .env ]]; then
  echo "No .env found, generating one..."
  ./scripts/generate-secrets.sh
fi

set -a
source .env
set +a

echo "Starting local Postgres (dev + test)..."
docker compose --profile local up -d

echo "Waiting for Postgres to become ready..."
until docker compose exec -T postgres-local pg_isready -U "$LOCAL_ADMIN_USER" >/dev/null 2>&1; do
  sleep 1
done

echo "Applying Alembic migrations to DEV..."
ALEMBIC_TARGET=dev alembic upgrade head

echo "Applying Alembic migrations to TEST..."
ALEMBIC_TARGET=test alembic upgrade head

echo "Done. dev_user -> $DEV_DB_NAME, test_user -> $TEST_DB_NAME on localhost:$LOCAL_DB_PORT"
