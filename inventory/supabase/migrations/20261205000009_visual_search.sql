-- =============================================================================
-- P4 – Visual product search + private product images
--
--  * product-images bucket becomes PRIVATE. Browsers never read it directly:
--    the app server checks the user (RLS below) and hands out signed URLs that
--    expire after a few minutes. Uploads go through the app server only
--    (validation, metadata stripping), so no storage policy lets a browser
--    write either.
--  * product_images: several reference photos per product, each with an
--    image-embedding vector (pgvector) used for "search by photo".
--  * products.manufacturer / products.model (shown in search results).
--  * vision_match(): nearest reference photos -> best products with stock per store.
--  * vision_reviews: photos technicians could not match, for a manager to identify.
-- Existing data is preserved: legacy public URLs in products.image_url are
-- converted to storage paths and queued for indexing.
-- =============================================================================

create extension if not exists vector with schema extensions;
-- (Supabase already grants this; repeated here for plain PostgreSQL installs.)
grant usage on schema extensions to authenticated, service_role;

-- ---------------------------------------------------------------------------
-- Products: manufacturer / model
-- ---------------------------------------------------------------------------
alter table public.products
  add column if not exists manufacturer text check (manufacturer is null or length(manufacturer) <= 120),
  add column if not exists model        text check (model is null or length(model) <= 120);
grant update (manufacturer, model) on public.products to authenticated;

create or replace view public.product_overview with (security_invoker = true) as
select
  p.id, p.name, p.sku, p.barcode, p.barcode_format, p.barcode_source, p.barcode_normalized,
  p.category_id, p.image_url, p.current_stock, p.minimum_stock, p.location_id,
  p.purchase_price, p.selling_price, p.supplier_id, p.unit, p.notes, p.active,
  p.created_by, p.created_at, p.updated_at,
  c.name  as category_name,
  lp.path as location_path,
  lp.label as location_label,
  s.name  as supplier_name,
  public.stock_status(p.current_stock, p.minimum_stock, p.critical_stock) as status,
  (p.current_stock * coalesce(p.purchase_price, 0))::numeric(16, 3) as stock_value,
  p.part_number, p.critical_stock, p.expiry_date,
  case when p.expiry_date is null then null else (p.expiry_date - current_date) end as days_to_expiry,
  p.manufacturer, p.model
from public.products p
left join public.categories c on c.id = p.category_id
left join public.location_paths lp on lp.id = p.location_id
left join public.suppliers s on s.id = p.supplier_id;

-- manufacturer / model through product_create (the function itself is unchanged;
-- it inserts the row, this trigger copies the extra keys from the same payload).
-- product_create passes p_data only to its INSERT, so the values are taken from
-- a transaction-local setting that the RPC wrapper below sets.
create or replace function public.product_create_ext(p_data jsonb, p_initial_quantity int default 0, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_res jsonb;
  v_id uuid;
begin
  v_res := public.product_create(p_data, p_initial_quantity, p_request_id);
  v_id := (v_res -> 'product' ->> 'id')::uuid;
  if not coalesce((v_res ->> 'duplicate')::boolean, false)
     and (p_data ? 'manufacturer' or p_data ? 'model') then
    update public.products
       set manufacturer = nullif(btrim(p_data ->> 'manufacturer'), ''),
           model        = nullif(btrim(p_data ->> 'model'), '')
     where id = v_id;
    v_res := jsonb_set(v_res, '{product}', (select to_jsonb(p) from public.products p where p.id = v_id));
  end if;
  return v_res;
end $$;

-- ---------------------------------------------------------------------------
-- Reference photos
-- ---------------------------------------------------------------------------
create table public.product_images (
  id             uuid primary key default gen_random_uuid(),
  product_id     uuid not null references public.products (id) on delete cascade,
  path           text not null unique check (path ~ '^products/[A-Za-z0-9/_.-]+$' and path !~ '\.\.'),
  thumb_path     text not null check (thumb_path ~ '^products/[A-Za-z0-9/_.-]+$' and thumb_path !~ '\.\.'),
  width          int,
  height         int,
  bytes          int,
  view_label     text check (view_label is null or length(view_label) <= 40),
  sort_order     int not null default 0,
  source         text not null default 'upload' check (source in ('upload', 'legacy', 'review')),
  status         text not null default 'pending' check (status in ('pending', 'ready', 'failed')),
  embedding      extensions.vector(384),
  embedding_model text,
  attempts       int not null default 0,
  error          text,
  processed_at   timestamptz,
  created_by     uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at     timestamptz not null default now()
);
create index product_images_product_idx on public.product_images (product_id, sort_order, created_at);
create index product_images_pending_idx on public.product_images (created_at) where status = 'pending';
-- Approximate nearest-neighbour index (cosine). Exact enough at this size and
-- keeps search fast if the catalogue grows to many thousands of photos.
create index product_images_embedding_idx on public.product_images
  using hnsw (embedding extensions.vector_cosine_ops) with (m = 16, ef_construction = 64);

alter table public.product_images enable row level security;
revoke all on public.product_images from anon, authenticated;
create policy product_images_select on public.product_images for select to authenticated
  using (public.has_role('employee'));
-- Read-only for browsers; the app server (service role) inserts, reorders and deletes.
grant select (id, product_id, path, thumb_path, width, height, bytes, view_label, sort_order, source, status,
              embedding_model, error, processed_at, created_by, created_at)
  on public.product_images to authenticated;

-- products.image_url = the cover photo's thumbnail path (first photo). It is
-- maintained here and can no longer be set by browsers to an arbitrary URL.
create or replace function public.products_guard_image_url()
returns trigger language plpgsql as $$
begin
  if coalesce(current_setting('app.image_sync', true), '') = 'on' then return new; end if;
  if tg_op = 'INSERT' then
    new.image_url := null;
  else
    new.image_url := old.image_url;
  end if;
  return new;
end $$;
create trigger products_guard_image_url before insert or update of image_url on public.products
  for each row execute function public.products_guard_image_url();

create or replace function public.product_images_sync_cover(p_product_id uuid)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_thumb text;
begin
  select thumb_path into v_thumb from public.product_images
   where product_id = p_product_id order by sort_order, created_at, id limit 1;
  perform set_config('app.image_sync', 'on', true);
  update public.products set image_url = v_thumb where id = p_product_id and image_url is distinct from v_thumb;
  perform set_config('app.image_sync', '', true);
end $$;

create or replace function public.product_images_after_change()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  if tg_op in ('INSERT', 'UPDATE') then perform public.product_images_sync_cover(new.product_id); end if;
  if tg_op in ('DELETE', 'UPDATE') then
    if tg_op = 'DELETE' or old.product_id <> new.product_id then
      -- The product may itself be being deleted (cascade): ignore then.
      perform public.product_images_sync_cover(old.product_id);
    end if;
  end if;
  return null;
end $$;
create trigger product_images_after_change after insert or delete or update of sort_order, thumb_path, product_id
  on public.product_images for each row execute function public.product_images_after_change();

-- Files of deleted photos (also when a product is deleted) are queued here and
-- removed from storage by the indexing worker, so nothing is left behind.
create table public.image_trash (
  path        text primary key,
  queued_at   timestamptz not null default now()
);
alter table public.image_trash enable row level security;
revoke all on public.image_trash from anon, authenticated;
grant all on public.image_trash to service_role;

create or replace function public.product_images_trash()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  insert into public.image_trash (path) values (old.path) on conflict do nothing;
  if old.thumb_path <> old.path then
    insert into public.image_trash (path) values (old.thumb_path) on conflict do nothing;
  end if;
  return null;
end $$;
create trigger product_images_trash after delete on public.product_images
  for each row execute function public.product_images_trash();

-- ---------------------------------------------------------------------------
-- Storage: make the bucket private and close every browser path into it.
-- ---------------------------------------------------------------------------
update storage.buckets
   set public = false,
       file_size_limit = 8388608,
       allowed_mime_types = array['image/jpeg']
 where id = 'product-images';
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('product-images', 'product-images', false, 8388608, array['image/jpeg'])
on conflict (id) do nothing;

drop policy if exists "product images are public" on storage.objects;
drop policy if exists "staff upload product images" on storage.objects;
drop policy if exists "staff update product images" on storage.objects;
drop policy if exists "admins delete product images" on storage.objects;
-- No replacement policies on purpose: only the service role (app server)
-- reads or writes this bucket, after its own permission checks.

-- ---------------------------------------------------------------------------
-- Legacy photos: public URL -> storage path, queued for indexing.
-- ---------------------------------------------------------------------------
insert into public.product_images (product_id, path, thumb_path, source, status, created_by, created_at)
select p.id, m.path, m.path, 'legacy', 'pending', p.created_by, p.updated_at
  from public.products p
  cross join lateral (select substring(p.image_url from '/storage/v1/object/(?:public|sign|authenticated)/product-images/(products/[A-Za-z0-9/_.-]+?)(?:\?.*)?$') as path) m
 where m.path is not null and m.path !~ '\.\.'
on conflict (path) do nothing;

do $$ begin
  perform set_config('app.image_sync', 'on', true);
  update public.products p
     set image_url = substring(p.image_url from '/storage/v1/object/(?:public|sign|authenticated)/product-images/(products/[A-Za-z0-9/_.-]+?)(?:\?.*)?$')
   where p.image_url ~ '/storage/v1/object/(public|sign|authenticated)/product-images/products/' and p.image_url !~ '\.\.';
  perform set_config('app.image_sync', '', true);
end $$;

-- ---------------------------------------------------------------------------
-- Search: nearest reference photos, grouped per product, with stock per store.
-- Similarity is cosine (1 = identical photo). It is a visual resemblance score,
-- not an identification: results always show the part number to verify.
-- ---------------------------------------------------------------------------
create or replace function public.vision_match(p_embedding extensions.vector(384), p_model text, p_limit int default 8)
returns table (
  product_id uuid, similarity real, second_similarity real, matched_images int, image_id uuid, image_thumb text,
  name text, part_number text, sku text, barcode text, manufacturer text, model text, unit text,
  cover_thumb text, current_stock int, active boolean, stores jsonb)
language plpgsql stable security definer
set search_path = public, extensions, pg_temp as $$
begin
  if not public.has_role('employee') then
    raise exception 'You do not have permission to do this.' using errcode = '42501', hint = 'FORBIDDEN';
  end if;
  perform set_config('hnsw.ef_search', '200', true);
  return query
  with cand as (
    select i.id, i.product_id, i.thumb_path, (1 - (i.embedding <=> p_embedding))::real as sim
      from public.product_images i
     where i.status = 'ready' and i.embedding_model = p_model and i.embedding is not null
     order by i.embedding <=> p_embedding
     limit 200
  ), ranked as (
    select c.*, row_number() over (partition by c.product_id order by c.sim desc) as rn,
           count(*) over (partition by c.product_id) as n
      from cand c
  ), best as (
    select r.product_id, r.sim, r.id, r.thumb_path, r.n,
           (select r2.sim from ranked r2 where r2.product_id = r.product_id and r2.rn = 2) as sim2
      from ranked r where r.rn = 1
  )
  select b.product_id, b.sim, b.sim2, b.n::int, b.id, b.thumb_path,
         p.name, p.part_number, p.sku, p.barcode, p.manufacturer, p.model, p.unit,
         p.image_url, p.current_stock, p.active,
         coalesce((select jsonb_agg(jsonb_build_object('store_id', s.store_id, 'store_name', coalesce(s.store_name, 'Unassigned'), 'quantity', s.qty)
                                    order by s.store_name nulls last)
                     from (select lp.root_id as store_id, st.name as store_name, sum(sl.quantity)::int as qty
                             from public.stock_levels sl
                             left join public.location_paths lp on lp.id = sl.location_id
                             left join public.locations st on st.id = lp.root_id
                            where sl.product_id = b.product_id
                            group by lp.root_id, st.name
                           having sum(sl.quantity) <> 0) s), '[]'::jsonb)
    from best b join public.products p on p.id = b.product_id
   order by b.sim desc
   limit greatest(1, least(coalesce(p_limit, 8), 20));
end $$;

-- ---------------------------------------------------------------------------
-- Photos that found no good match: "please identify this".
-- ---------------------------------------------------------------------------
create table public.vision_reviews (
  id                   uuid primary key default gen_random_uuid(),
  photo_path           text not null check (photo_path ~ '^reviews/[A-Za-z0-9/_.-]+$' and photo_path !~ '\.\.'),
  thumb_path           text not null check (thumb_path ~ '^reviews/[A-Za-z0-9/_.-]+$' and thumb_path !~ '\.\.'),
  note                 text check (note is null or length(note) <= 500),
  candidates           jsonb not null default '[]'::jsonb,
  status               text not null default 'open' check (status in ('open', 'resolved', 'dismissed')),
  resolved_product_id  uuid references public.products (id) on delete set null,
  resolution_note      text check (resolution_note is null or length(resolution_note) <= 500),
  added_as_reference   boolean not null default false,
  resolved_by          uuid references public.profiles (id) on delete set null,
  resolved_at          timestamptz,
  created_by           uuid references public.profiles (id) on delete set null default auth.uid(),
  created_by_name      text,
  created_at           timestamptz not null default now()
);
create index vision_reviews_open_idx on public.vision_reviews (created_at desc) where status = 'open';
alter table public.vision_reviews enable row level security;
revoke all on public.vision_reviews from anon, authenticated;
-- The person who sent it sees their own; product editors see all.
create policy vision_reviews_select on public.vision_reviews for select to authenticated
  using (public.has_role('employee') and (created_by = auth.uid() or public.has_permission('products.edit')));
grant select on public.vision_reviews to authenticated;

-- Notify on a new request (in-app notification list).
create or replace function public.vision_reviews_notify()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  insert into public.notifications (kind, title, body)
  values ('info', 'Photo sent for identification',
          format('%s could not find a match and asked for help. Open Products → Photo requests.', coalesce(new.created_by_name, 'A technician')));
  return null;
end $$;
create trigger vision_reviews_notify after insert on public.vision_reviews
  for each row execute function public.vision_reviews_notify();

-- Indexing status for the admin view.
create or replace function public.vision_status()
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select case when not public.has_role('employee') then null else jsonb_build_object(
    'images', (select count(*) from public.product_images),
    'ready', (select count(*) from public.product_images where status = 'ready'),
    'pending', (select count(*) from public.product_images where status = 'pending'),
    'failed', (select count(*) from public.product_images where status = 'failed'),
    'products_with_photos', (select count(distinct product_id) from public.product_images),
    'open_reviews', (select count(*) from public.vision_reviews where status = 'open')) end
$$;

revoke all on function public.vision_match(extensions.vector, text, int) from public, anon;
grant execute on function public.vision_match(extensions.vector, text, int) to authenticated, service_role;
revoke all on function public.product_create_ext(jsonb, int, uuid) from public, anon;
grant execute on function public.product_create_ext(jsonb, int, uuid) to authenticated;
revoke all on function public.vision_status() from public, anon;
revoke all on function public.products_guard_image_url(), public.product_images_after_change(), public.product_images_trash(), public.vision_reviews_notify() from public, anon, authenticated;
grant execute on function public.vision_status() to authenticated;
revoke all on function public.product_images_sync_cover(uuid) from public, anon, authenticated;
grant execute on function public.product_images_sync_cover(uuid) to service_role;
grant all on public.product_images, public.vision_reviews to service_role;
