#!/usr/bin/env bash
# End-to-end test: real PostgreSQL + Supabase API stub + production build of
# the app + Chromium with a fake camera that shows an EAN-13 barcode.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
PGBIN="${PGBIN:-$(ls -d /usr/lib/postgresql/*/bin 2>/dev/null | sort -V | tail -1)}"
WORK="$(mktemp -d)"
PORT=55433; API=54321; APP=3100
RUNAS=(); [ "$(id -u)" = "0" ] && { chown -R postgres "$WORK"; RUNAS=(runuser -u postgres --); }
PIDS=()
cleanup() { for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done; pkill -f "next start -p $APP" 2>/dev/null || true; pkill -f "supabase-stub-server.mjs $API" 2>/dev/null || true; "${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$WORK"; }
trap cleanup EXIT

"${RUNAS[@]}" "$PGBIN/initdb" -D "$WORK/db" -U postgres -A trust >/dev/null
"${RUNAS[@]}" "$PGBIN/pg_ctl" -D "$WORK/db" -o "-p $PORT -k $WORK -c listen_addresses=''" -l "$WORK/pg.log" -w start >/dev/null
export PGHOST="$WORK" PGPORT="$PORT" PGUSER=postgres PGDATABASE=postgres
psql -q -v ON_ERROR_STOP=1 -f "$ROOT/tests/db/supabase_stub.sql"
for f in "$ROOT"/supabase/migrations/*.sql; do psql -q -v ON_ERROR_STOP=1 -f "$f"; done
psql -q -v ON_ERROR_STOP=1 -f "$HERE/seed.sql" >/dev/null

# Fake camera: EAN-13 6291041500213 printed on a label, filmed at 1280x720.
node -e '
const bwip=require("bwip-js");
bwip.toBuffer({bcid:"ean13",text:"6291041500213",scale:3,height:18,includetext:true,paddingwidth:14,paddingheight:10,backgroundcolor:"FFFFFF"})
 .then(b=>require("fs").writeFileSync(process.argv[1],b));' "$WORK/ean.png"
ffmpeg -loglevel error -y -f lavfi -i color=c=0x8a8f98:s=1280x720:r=15 -loop 1 -i "$WORK/ean.png" \
  -filter_complex "[1]scale=iw*1.15:-1[b];[0][b]overlay=(W-w)/2:(H-h)/2,noise=alls=10:allf=t,format=yuv420p" -t 3 "$WORK/cam.y4m"

mkdir -p "$WORK/storage"
STUB_STORAGE_DIR="$WORK/storage" node "$HERE/supabase-stub-server.mjs" $API > "$WORK/api.log" 2>&1 & PIDS+=($!)

cd "$ROOT"
export NEXT_PUBLIC_SUPABASE_URL="http://localhost:$API" NEXT_PUBLIC_SUPABASE_ANON_KEY="test-anon-key" NEXT_TELEMETRY_DISABLED=1
# Server-side key of the stub (test value, not a real secret) + the photo-search model.
export SUPABASE_SERVICE_ROLE_KEY="service-role-test-key"
NODE_USE_ENV_PROXY=1 node --no-warnings scripts/vision-download-model.mjs >/dev/null || { echo "photo-search model missing"; exit 1; }
if [ "${SKIP_BUILD:-0}" != "1" ]; then npx next build > "$WORK/build.log" 2>&1 || { tail -40 "$WORK/build.log"; exit 1; }; fi
npx next start -p $APP > "$WORK/app.log" 2>&1 & PIDS+=($!)
for i in $(seq 1 60); do curl -s -o /dev/null "http://localhost:$APP/login" && break; sleep 0.5; done

CAMERA="$WORK/cam.y4m" APP_URL="http://localhost:$APP" API_URL="http://localhost:$API" SHOTS="${SHOTS:-$ROOT/test-results}" node "$HERE/app.e2e.mjs" || { echo "--- api log"; tail -30 "$WORK/api.log"; echo "--- app log"; tail -30 "$WORK/app.log"; exit 1; }
