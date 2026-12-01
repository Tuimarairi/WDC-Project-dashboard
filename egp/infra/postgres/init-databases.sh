#!/bin/bash
# Runs once, on the first start of an empty Postgres volume.
# One database and one owner per service, so a compromised service cannot read another's data.
set -euo pipefail

create() {
  local db="$1" user="$2" pass="$3"
  psql -v ON_ERROR_STOP=1 --username postgres \
    -v db="$db" -v usr="$user" -v pass="$pass" <<'SQL'
CREATE ROLE :"usr" LOGIN PASSWORD :'pass';
CREATE DATABASE :"db" OWNER :"usr";
REVOKE ALL ON DATABASE :"db" FROM PUBLIC;
SQL
}

create keycloak keycloak "$KEYCLOAK_DB_PASSWORD"
create metabase metabase "$METABASE_DB_PASSWORD"
create n8n n8n "$N8N_DB_PASSWORD"
