#!/usr/bin/env bash
# Upgrade test for the visual-search migration: a database that has products
# with old PUBLIC image URLs is migrated, and the photos must end up as private
# storage paths queued for indexing. Uses a second database in the running
# test cluster (PGHOST/PGPORT come from run.sh).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
DB=upgrade_images
psql -q -d postgres -c "drop database if exists $DB" 2>/dev/null -c "create database $DB"
export PGDATABASE=$DB
# roles already exist cluster-wide
grep -v '^create role' "$HERE/supabase_stub.sql" | psql -q -v ON_ERROR_STOP=1 >/dev/null
VISION=$(ls "$ROOT"/supabase/migrations/*_visual_search.sql)
for f in "$ROOT"/supabase/migrations/*.sql; do
  [ "$f" = "$VISION" ] && continue
  case "$(basename "$f")" in 2026120[5-9]*|202[7-9]*) continue;; esac
  psql -q -v ON_ERROR_STOP=1 -f "$f" >/dev/null 2>&1
done
psql -q -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
insert into auth.users (id, email) values ('00000000-0000-0000-0000-00000000000a', 'a@example.com');
insert into public.products (name, image_url) values
  ('Legacy A', 'https://abc.supabase.co/storage/v1/object/public/product-images/products/11111111-aaaa.jpg'),
  ('Legacy B', 'https://abc.supabase.co/storage/v1/object/public/product-images/products/22222222-bbbb.jpg?v=2'),
  ('External', 'https://example.com/pic.png'),
  ('Sneaky', 'https://abc.supabase.co/storage/v1/object/public/product-images/products/../reviews/x.jpg'),
  ('No photo', null);
insert into storage.objects (bucket_id, name) values ('product-images', 'products/11111111-aaaa.jpg');
SQL
psql -q -v ON_ERROR_STOP=1 -f "$VISION" >/dev/null
psql -q -v ON_ERROR_STOP=1 -At <<'SQL'
do $$
declare r record;
begin
  select * into r from public.products where name = 'Legacy A';
  if r.image_url <> 'products/11111111-aaaa.jpg' then raise exception 'FAIL: Legacy A url -> %', r.image_url; end if;
  if (select image_url from public.products where name = 'Legacy B') <> 'products/22222222-bbbb.jpg' then raise exception 'FAIL: Legacy B (query string)'; end if;
  if (select image_url from public.products where name = 'External') <> 'https://example.com/pic.png' then raise exception 'FAIL: external URL must be kept'; end if;
  if (select image_url from public.products where name = 'Sneaky') not like 'https://%' then raise exception 'FAIL: traversal path converted'; end if;
  if (select count(*) from public.product_images where source = 'legacy' and status = 'pending') <> 2 then raise exception 'FAIL: legacy photos not queued'; end if;
  if exists (select 1 from public.product_images where path like '%..%') then raise exception 'FAIL: traversal row'; end if;
  if (select public from storage.buckets where id = 'product-images') then raise exception 'FAIL: bucket still public'; end if;
  if exists (select 1 from pg_policies where schemaname = 'storage') then raise exception 'FAIL: storage policies left'; end if;
  if (select count(*) from storage.objects) <> 1 then raise exception 'FAIL: files must not be touched'; end if;
  raise notice 'PASS: upgrade converts legacy public URLs to private paths, keeps data, closes the bucket';
end $$;
SQL
psql -q -d postgres -c "drop database $DB"
