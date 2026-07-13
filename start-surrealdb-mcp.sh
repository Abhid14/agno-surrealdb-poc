#!/usr/bin/env bash
set -euo pipefail

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

: "${SURREALDB_URL:?Missing SURREALDB_URL}"
: "${SURREALDB_USER:?Missing SURREALDB_USER}"
: "${SURREALDB_PASSWORD:?Missing SURREALDB_PASSWORD}"
: "${SURREALDB_NAMESPACE:?Missing SURREALDB_NAMESPACE}"
: "${SURREALDB_DATABASE:?Missing SURREALDB_DATABASE}"

endpoint="${SURREALDB_URL%/version}"
endpoint="${endpoint%/}"

exec docker run --rm \
  -p "${SURREALDB_MCP_PORT:-8080}:8080" \
  --pull always \
  surrealdb/surrealmcp:latest \
  start \
  --auth-disabled \
  --bind-address 0.0.0.0:8080 \
  --server-url "http://127.0.0.1:${SURREALDB_MCP_PORT:-8080}" \
  --endpoint "$endpoint" \
  --ns "$SURREALDB_NAMESPACE" \
  --db "$SURREALDB_DATABASE" \
  --user "$SURREALDB_USER" \
  --pass "$SURREALDB_PASSWORD"
