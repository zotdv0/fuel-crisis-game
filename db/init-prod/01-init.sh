#!/bin/bash
# Runs once, only on first container start (empty data volume), on the server.
#
# - PROD_ADMIN_USER owns the database/schema (all privileges) and is the
#   only role that should ever run Alembic migrations.
# - PROD_APP_USER is what the running application connects as: SELECT,
#   INSERT, UPDATE, DELETE only -- no CREATE/ALTER/DROP. Default privileges
#   are set so tables created LATER by migrations are automatically usable
#   by the app user too, with no manual re-grant per migration.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "postgres" <<-EOSQL
    CREATE USER "${PROD_ADMIN_USER}" WITH PASSWORD '${PROD_ADMIN_PASSWORD}';
    CREATE DATABASE "${PROD_DB_NAME}" OWNER "${PROD_ADMIN_USER}";

    CREATE USER "${PROD_APP_USER}" WITH PASSWORD '${PROD_APP_PASSWORD}';
EOSQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "${PROD_DB_NAME}" <<-EOSQL
    ALTER SCHEMA public OWNER TO "${PROD_ADMIN_USER}";

    GRANT CONNECT ON DATABASE "${PROD_DB_NAME}" TO "${PROD_APP_USER}";
    GRANT USAGE ON SCHEMA public TO "${PROD_APP_USER}";

    -- covers any tables/sequences that already exist at init time
    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "${PROD_APP_USER}";
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "${PROD_APP_USER}";

    -- covers tables/sequences created later by migrations (run as PROD_ADMIN_USER)
    ALTER DEFAULT PRIVILEGES FOR ROLE "${PROD_ADMIN_USER}" IN SCHEMA public
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "${PROD_APP_USER}";
    ALTER DEFAULT PRIVILEGES FOR ROLE "${PROD_ADMIN_USER}" IN SCHEMA public
        GRANT USAGE, SELECT ON SEQUENCES TO "${PROD_APP_USER}";
EOSQL
