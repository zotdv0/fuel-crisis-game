#!/bin/bash
# Destroys the LOCAL (dev + test) containers and volumes. Never targets prod
# -- there is no --profile prod call here on purpose.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "This will stop the local containers and DELETE the dev/test database volumes."
read -rp "Type 'yes' to continue: " confirm
[[ "$confirm" == "yes" ]] || { echo "Aborted."; exit 1; }

docker compose --profile local down -v
echo "Local dev/test environment removed. Run scripts/setup.sh to recreate it."
