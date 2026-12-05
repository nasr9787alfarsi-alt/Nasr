#!/usr/bin/env bash
# Spins up a throw-away PostgreSQL cluster, applies the Supabase stub + all
# migrations, then runs the SQL test-suite and the concurrency test.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PGBIN="${PGBIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
DATA="$(mktemp -d)"
PORT="${PGPORT_TEST:-55432}"
SOCK="$DATA"
RUNAS=()
if [ "$(id -u)" = "0" ]; then
  chown -R postgres "$DATA"; RUNAS=(runuser -u postgres --)
fi
cleanup() { "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$DATA/db" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$DATA"; }
trap cleanup EXIT

"${RUNAS[@]}" "$PGBIN/initdb" -D "$DATA/db" -U postgres -A trust >/dev/null
"${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$DATA/db" -o "-p $PORT -k $SOCK -c listen_addresses=''" -l "$DATA/log" -w start >/dev/null
export PGHOST="$SOCK" PGPORT="$PORT" PGUSER=postgres PGDATABASE=postgres

psql -q -v ON_ERROR_STOP=1 -f "$HERE/supabase_stub.sql"
for f in "$ROOT"/supabase/migrations/*.sql; do
  echo "applying $(basename "$f")"
  psql -q -v ON_ERROR_STOP=1 -f "$f"
done
echo "running SQL tests"
for t in tests.sql advanced.sql stores.sql vision.sql; do
  psql -q -v ON_ERROR_STOP=1 -f "$HERE/$t" 2>&1 | sed -e "s/^psql:[^ ]* NOTICE:  //"; test "${PIPESTATUS[0]}" = 0
done
echo "running upgrade test (legacy public image URLs -> private photos)"
bash "$HERE/upgrade_images.sh"
echo "running concurrency test"
node "$HERE/concurrency.test.mjs"
