#!/usr/bin/env bash
# Photo-search pipeline tests: real PostgreSQL (pgvector) with all migrations,
# the Supabase stub with storage emulation, and the real DINOv2 model.
# Needs the model files (npm run vision:model, or VISION_MODEL_DIR).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PGBIN="${PGBIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
WORK="$(mktemp -d)"
PORT="${VISION_TEST_PGPORT:-55436}"; API="${VISION_TEST_API:-54336}"
RUNAS=(); [ "$(id -u)" = "0" ] && { chown -R postgres "$WORK"; RUNAS=(runuser -u postgres --); }
PIDS=()
cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$WORK"; }
trap cleanup EXIT

(cd "$ROOT" && NODE_USE_ENV_PROXY=1 node --no-warnings scripts/vision-download-model.mjs >/dev/null) || { echo "model files missing and could not be downloaded"; exit 1; }
"${RUNAS[@]}" "$PGBIN/initdb" -D "$WORK/db" -U postgres -A trust >/dev/null
"${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -o "-p $PORT -k $WORK -c listen_addresses=''" -l "$WORK/pg.log" -w start >/dev/null
export PGHOST="$WORK" PGPORT="$PORT" PGUSER=postgres PGDATABASE=postgres
psql -q -v ON_ERROR_STOP=1 -f "$ROOT/tests/db/supabase_stub.sql"
for f in "$ROOT"/supabase/migrations/*.sql; do psql -q -v ON_ERROR_STOP=1 -f "$f" 2>&1 | grep -v NOTICE || true; done
psql -q -v ON_ERROR_STOP=1 -f "$ROOT/tests/e2e/seed.sql" >/dev/null
mkdir -p "$WORK/storage"
STUB_STORAGE_DIR="$WORK/storage" node "$ROOT/tests/e2e/supabase-stub-server.mjs" $API > "$WORK/api.log" 2>&1 & PIDS+=($!)
for i in $(seq 1 40); do curl -s -o /dev/null "http://localhost:$API/rest/v1/" && break; sleep 0.25; done
cd "$ROOT"
SUPABASE_TEST_URL="http://localhost:$API" node "$HERE/pipeline.test.mjs" || { echo "--- api log"; tail -30 "$WORK/api.log"; exit 1; }
