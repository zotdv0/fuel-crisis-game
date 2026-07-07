#!/bin/bash
# Generates .env from .env.example, replacing every *_PASSWORD value with a
# random 24-character secret. Non-password values (names, ports, users) are
# copied as-is from the template -- review them before use.
set -euo pipefail
cd "$(dirname "$0")/.."

ENV_FILE=".env"
TEMPLATE=".env.example"

if [[ -f "$ENV_FILE" ]]; then
  echo "Error: $ENV_FILE already exists. Remove it first if you really want to regenerate secrets." >&2
  exit 1
fi

if ! command -v openssl >/dev/null 2>&1; then
  echo "Error: openssl is required to generate passwords." >&2
  exit 1
fi

gen_pw() { openssl rand -base64 32 | tr -dc 'A-Za-z0-9' | cut -c1-24; }

cp "$TEMPLATE" "$ENV_FILE"

while IFS='=' read -r key _; do
  [[ -z "$key" || "$key" == \#* ]] && continue
  if [[ "$key" == *_PASSWORD ]]; then
    pw=$(gen_pw)
    esc_pw=$(printf '%s' "$pw" | sed -e 's/[\/&]/\\&/g')
    sed -i.bak "s/^${key}=.*/${key}=${esc_pw}/" "$ENV_FILE"
  fi
done < "$TEMPLATE"

rm -f "${ENV_FILE}.bak"
chmod 600 "$ENV_FILE"

echo "Generated $ENV_FILE with fresh random passwords."
echo "Review DB names / usernames / ports."
