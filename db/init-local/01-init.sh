#!/bin/bash
# Runs once, only on first container start (empty data volume).
# Creates dev_user/dev db and test_user/test db, each the owner of its own db.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "postgres" <<-EOSQL
    CREATE USER "${DEV_DB_USER}" WITH PASSWORD '${DEV_DB_PASSWORD}';
    CREATE DATABASE "${DEV_DB_NAME}" OWNER "${DEV_DB_USER}";

    CREATE USER "${TEST_DB_USER}" WITH PASSWORD '${TEST_DB_PASSWORD}';
    CREATE DATABASE "${TEST_DB_NAME}" OWNER "${TEST_DB_USER}";
EOSQL

# Being the DB owner is not enough: the "public" schema inside a fresh
# database is still owned by the bootstrap superuser. Hand it over so each
# user has full (all-privileges) control of their own database.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "${DEV_DB_NAME}" <<-EOSQL
    ALTER SCHEMA public OWNER TO "${DEV_DB_USER}";
EOSQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "${TEST_DB_NAME}" <<-EOSQL
    ALTER SCHEMA public OWNER TO "${TEST_DB_USER}";
EOSQL
