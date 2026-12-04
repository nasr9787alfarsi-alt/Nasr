#!/usr/bin/env bash
# Excel sync integration tests: real PostgreSQL with all migrations, the
# Supabase API stub, and a MOCK of Microsoft Graph (tests/excel/graph-mock.mjs).
# Real Microsoft 365 verification is separate: scripts/excel-verify-live.mjs.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PGBIN="${PGBIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
WORK="$(mktemp -d)"
PORT="${EXCEL_TEST_PGPORT:-55434}"; API="${EXCEL_TEST_API:-54331}"
RUNAS=(); [ "$(id -u)" = "0" ] && { chown -R postgres "$WORK"; RUNAS=(runuser -u postgres --); }
PIDS=()
cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$WORK"; }
trap cleanup EXIT

run_file() {
  local file="$1"
  "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -m immediate stop >/dev/null 2>&1 || true
  rm -rf "$WORK/db"
  "${RUNAS[@]}" "$PGBIN/initdb" -D "$WORK/db" -U postgres -A trust >/dev/null
  "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -o "-p $PORT -k $WORK -c listen_addresses='' -c max_connections=200" -l "$WORK/pg.log" -w start >/dev/null
  export PGHOST="$WORK" PGPORT="$PORT" PGUSER=postgres PGDATABASE=postgres
  psql -q -v ON_ERROR_STOP=1 -f "$ROOT/tests/db/supabase_stub.sql"
  for f in "$ROOT"/supabase/migrations/*.sql; do psql -q -v ON_ERROR_STOP=1 -f "$f"; done
  psql -q -v ON_ERROR_STOP=1 -f "$ROOT/tests/e2e/seed.sql" >/dev/null
  node "$ROOT/tests/e2e/supabase-stub-server.mjs" $API > "$WORK/api.log" 2>&1 & local stub=$!; PIDS+=($stub)
  for i in $(seq 1 40); do curl -s -o /dev/null "http://localhost:$API/rest/v1/" && break; sleep 0.25; done
  (cd "$ROOT" && SUPABASE_TEST_URL="http://localhost:$API" node "$file") || { echo "--- api log"; tail -30 "$WORK/api.log"; exit 1; }
  kill $stub 2>/dev/null || true; wait $stub 2>/dev/null || true
}

if [ -n "${EXCEL_TEST_FILE:-}" ]; then run_file "$EXCEL_TEST_FILE"; else
  run_file "$HERE/report.test.mjs"   # P2: reporting workbook (default mode)
  run_file "$HERE/sync.test.mjs"     # legacy Excel input sheets (admin-enabled)
fi
