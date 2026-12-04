-- =============================================================================
-- Inventory Management System — core schema
-- PostgreSQL / Supabase. Run with `supabase db push` or paste into SQL editor.
--
-- Design rules
--  * Stock is NEVER written directly by clients. `products.current_stock` and
--    `stock_levels` are only changed by SECURITY DEFINER functions that
--      1. lock the product row (SELECT ... FOR UPDATE) -> no race conditions
--      2. honour an idempotency key (request_id)        -> no duplicate scans
--      3. refuse negative stock unless settings allow it
--      4. write an immutable stock_movements row + audit_log row in the same
--         transaction.
--  * Stock is held per location (stock_levels). products.current_stock is the
--    total across locations, kept in sync by the same functions.
-- =============================================================================

create schema if not exists extensions;
create extension if not exists pg_trgm with schema extensions;
create extension if not exists pgcrypto with schema extensions;

-- ---------------------------------------------------------------------------
-- Types
-- ---------------------------------------------------------------------------
create type public.app_role       as enum ('admin', 'manager', 'employee');
create type public.movement_type  as enum ('initial', 'add', 'remove', 'transfer', 'adjust', 'receive');
create type public.restock_status as enum ('draft', 'ordered', 'received', 'cancelled');
create type public.location_kind  as enum ('warehouse', 'zone', 'rack', 'shelf', 'bin');

-- ---------------------------------------------------------------------------
-- Users / profiles
-- ---------------------------------------------------------------------------
create table public.profiles (
  id          uuid primary key references auth.users (id) on delete cascade,
  name        text not null default '',
  email       text,
  role        public.app_role not null default 'employee',
  active      boolean not null default false,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

create or replace function public.role_rank(r public.app_role)
returns int language sql immutable parallel safe as $$
  select case r when 'admin' then 3 when 'manager' then 2 when 'employee' then 1 else 0 end
$$;

-- Role of the calling user (NULL if not signed in or not active).
create or replace function public.current_app_role()
returns public.app_role language sql stable security definer
set search_path = public, pg_temp as $$
  select role from public.profiles where id = auth.uid() and active
$$;

create or replace function public.has_role(min_role public.app_role)
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(public.role_rank(public.current_app_role()) >= public.role_rank(min_role), false)
$$;

create or replace function public.current_user_name()
returns text language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(nullif(name, ''), email, 'Unknown') from public.profiles where id = auth.uid()
$$;

-- Raise a permission error unless the caller has at least `min_role`.
create or replace function public._require_role(min_role public.app_role)
returns void language plpgsql stable security definer
set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then
    raise exception 'You must be signed in.' using errcode = '42501', hint = 'NOT_AUTHENTICATED';
  end if;
  if not public.has_role(min_role) then
    raise exception 'Permission denied: % role required.', min_role using errcode = '42501', hint = 'FORBIDDEN';
  end if;
end $$;

-- New auth user -> profile. The very first user becomes an active admin;
-- everyone else starts as an INACTIVE employee until an admin/manager approves
-- (or is created active by an admin through the Users page).
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_first boolean;
begin
  perform pg_advisory_xact_lock(hashtext('inventory.first_admin'));
  select not exists (select 1 from public.profiles) into v_first;
  insert into public.profiles (id, name, email, role, active)
  values (
    new.id,
    coalesce(nullif(new.raw_user_meta_data ->> 'name', ''), split_part(coalesce(new.email, ''), '@', 1)),
    new.email,
    case when v_first then 'admin'::public.app_role else 'employee'::public.app_role end,
    v_first
  )
  on conflict (id) do nothing;
  return new;
end $$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Protect roles: who may change whom.
create or replace function public.profiles_guard()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_actor public.app_role;
begin
  new.updated_at := now();
  new.id := old.id;
  new.created_at := old.created_at;

  -- Last active admin can never be demoted / deactivated (applies to everyone).
  if old.role = 'admin' and old.active and (new.role <> 'admin' or not new.active) then
    if not exists (select 1 from public.profiles where role = 'admin' and active and id <> old.id) then
      raise exception 'Cannot remove the last active admin.' using errcode = '42501', hint = 'LAST_ADMIN';
    end if;
  end if;

  if auth.uid() is null then
    return new; -- service role / SQL console
  end if;

  v_actor := public.current_app_role();

  if v_actor = 'admin' then
    if old.id = auth.uid() and (new.role <> old.role or new.active <> old.active) then
      raise exception 'You cannot change your own role or status.' using errcode = '42501', hint = 'FORBIDDEN';
    end if;
    return new;
  end if;

  if old.id = auth.uid() then
    -- Users may only edit their own display name.
    if new.role <> old.role or new.active <> old.active or new.email is distinct from old.email then
      raise exception 'You cannot change your own role or status.' using errcode = '42501', hint = 'FORBIDDEN';
    end if;
    return new;
  end if;

  if v_actor = 'manager' then
    if old.role <> 'employee' or new.role <> 'employee' then
      raise exception 'Managers can only manage employees.' using errcode = '42501', hint = 'FORBIDDEN';
    end if;
    return new;
  end if;

  raise exception 'Permission denied.' using errcode = '42501', hint = 'FORBIDDEN';
end $$;

create trigger profiles_guard
  before update on public.profiles
  for each row execute function public.profiles_guard();

-- ---------------------------------------------------------------------------
-- Settings (single row)
-- ---------------------------------------------------------------------------
create table public.settings (
  id                             int primary key default 1 check (id = 1),
  company_name                   text not null default 'My Warehouse',
  currency                       text not null default 'USD',
  allow_negative_stock           boolean not null default false,
  employees_can_create_products  boolean not null default false,
  updated_at                     timestamptz not null default now()
);
insert into public.settings (id) values (1);

-- ---------------------------------------------------------------------------
-- Reference data
-- ---------------------------------------------------------------------------
create table public.categories (
  id          uuid primary key default gen_random_uuid(),
  name        text not null check (length(btrim(name)) > 0),
  created_at  timestamptz not null default now()
);
create unique index categories_name_key on public.categories (lower(btrim(name)));

insert into public.categories (name) values
  ('Electrical'), ('Tools'), ('Cables'), ('Spare Parts'), ('Electronics'), ('Safety'), ('Other');

create table public.locations (
  id          uuid primary key default gen_random_uuid(),
  name        text not null check (length(btrim(name)) > 0),
  kind        public.location_kind not null default 'shelf',
  parent_id   uuid references public.locations (id) on delete restrict,
  code        text,
  sort_order  int not null default 0,
  created_at  timestamptz not null default now()
);
create unique index locations_parent_name_key on public.locations (parent_id, lower(btrim(name))) nulls not distinct;
create index locations_parent_idx on public.locations (parent_id);

-- No cycles in the location tree.
create or replace function public.locations_no_cycle()
returns trigger language plpgsql as $$
begin
  if new.parent_id is not null then
    if new.parent_id = new.id or exists (
      with recursive up as (
        select id, parent_id from public.locations where id = new.parent_id
        union all
        select l.id, l.parent_id from public.locations l join up on l.id = up.parent_id
      ) select 1 from up where id = new.id
    ) then
      raise exception 'A location cannot be inside itself.' using hint = 'LOCATION_CYCLE';
    end if;
  end if;
  return new;
end $$;
create trigger locations_no_cycle before insert or update of parent_id on public.locations
  for each row execute function public.locations_no_cycle();

create view public.location_paths with (security_invoker = true) as
with recursive t as (
  select l.id, l.parent_id, l.name, l.kind, l.sort_order,
         l.name::text as path,
         case when l.kind = 'warehouse' then ''::text else l.name::text end as short_path,
         0 as depth, l.id as root_id
  from public.locations l where l.parent_id is null
  union all
  select l.id, l.parent_id, l.name, l.kind, l.sort_order,
         t.path || ' / ' || l.name,
         case when t.short_path = '' then l.name::text else t.short_path || ' / ' || l.name end,
         t.depth + 1, t.root_id
  from public.locations l join t on l.parent_id = t.id
)
select id, parent_id, name, kind, sort_order, path,
       coalesce(nullif(short_path, ''), path) as label, depth, root_id
from t;

create table public.suppliers (
  id            uuid primary key default gen_random_uuid(),
  name          text not null check (length(btrim(name)) > 0),
  contact_name  text,
  phone         text,
  email         text,
  notes         text,
  created_at    timestamptz not null default now()
);
create unique index suppliers_name_key on public.suppliers (lower(btrim(name)));

-- ---------------------------------------------------------------------------
-- Barcodes
-- ---------------------------------------------------------------------------
-- Canonical lookup key: UPC-A "036000291452" == EAN-13 "0036000291452".
-- Mirror of src/lib/barcode-core.mjs normalizeBarcode().
create or replace function public.normalize_barcode(p_code text, p_format text default null)
returns text language plpgsql immutable parallel safe as $$
declare
  c text := btrim(p_code);
  d text; last text; body text;
begin
  if c is null or c = '' then return null; end if;
  if p_format = 'upc_e' and c ~ '^[01][0-9]{7}$' then
    d := substr(c, 2, 6); last := substr(d, 6, 1);
    if last in ('0', '1', '2') then body := substr(d, 1, 2) || last || '0000' || substr(d, 3, 3);
    elsif last = '3' then body := substr(d, 1, 3) || '00000' || substr(d, 4, 2);
    elsif last = '4' then body := substr(d, 1, 4) || '00000' || substr(d, 5, 1);
    else body := substr(d, 1, 5) || '0000' || last;
    end if;
    c := substr(c, 1, 1) || body || substr(c, 8, 1);
  end if;
  if c ~ '^[0-9]{12}$' then return '0' || c; end if;
  if c ~ '^0[0-9]{13}$' then return substr(c, 2); end if;
  return c;
end $$;

create sequence public.internal_code_seq start 1000;

-- ---------------------------------------------------------------------------
-- Products & stock
-- ---------------------------------------------------------------------------
create table public.products (
  id                  uuid primary key default gen_random_uuid(),
  name                text not null check (length(btrim(name)) > 0),
  sku                 text,
  barcode             text,
  barcode_format      text,
  barcode_source      text not null default 'manufacturer' check (barcode_source in ('manufacturer', 'internal')),
  barcode_normalized  text generated always as (public.normalize_barcode(barcode, barcode_format)) stored,
  category_id         uuid references public.categories (id) on delete set null,
  image_url           text,
  current_stock       int not null default 0,
  minimum_stock       int not null default 0 check (minimum_stock >= 0),
  location_id         uuid references public.locations (id) on delete set null,
  purchase_price      numeric(14, 3) check (purchase_price >= 0),
  selling_price       numeric(14, 3) check (selling_price >= 0),
  supplier_id         uuid references public.suppliers (id) on delete set null,
  unit                text not null default 'pcs',
  notes               text,
  active              boolean not null default true,
  created_by          uuid references public.profiles (id) on delete set null,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now()
);
create unique index products_barcode_key on public.products (barcode_normalized) where barcode_normalized is not null;
create unique index products_sku_key on public.products (lower(btrim(sku))) where sku is not null and btrim(sku) <> '';
create index products_category_idx on public.products (category_id);
create index products_location_idx on public.products (location_id);
create index products_name_trgm on public.products using gin (name extensions.gin_trgm_ops);
create index products_sku_trgm on public.products using gin (sku extensions.gin_trgm_ops);
create index products_barcode_trgm on public.products using gin (barcode extensions.gin_trgm_ops);

create or replace function public.stock_status(p_current int, p_minimum int)
returns text language sql immutable parallel safe as $$
  select case
    when p_current <= 0 then 'out_of_stock'
    when p_minimum > 0 and p_current <= p_minimum then 'low_stock'
    else 'in_stock' end
$$;

create or replace function public.products_before_write()
returns trigger language plpgsql as $$
begin
  new.updated_at := now();
  new.name := btrim(new.name);
  new.sku := nullif(btrim(new.sku), '');
  new.barcode := nullif(btrim(new.barcode), '');
  if new.barcode is null then new.barcode_format := null; end if;
  if tg_op = 'INSERT' then
    new.created_by := coalesce(new.created_by, auth.uid());
  else
    new.created_by := old.created_by;
    new.created_at := old.created_at;
  end if;
  return new;
end $$;
create trigger products_before_write before insert or update on public.products
  for each row execute function public.products_before_write();

-- Quantity per product per location. location_id NULL = "Unassigned".
create table public.stock_levels (
  id          bigint generated always as identity primary key,
  product_id  uuid not null references public.products (id) on delete cascade,
  location_id uuid references public.locations (id) on delete restrict,
  quantity    int not null default 0,
  updated_at  timestamptz not null default now(),
  constraint stock_levels_product_location_key unique nulls not distinct (product_id, location_id)
);
create index stock_levels_location_idx on public.stock_levels (location_id);

create table public.stock_movements (
  id                bigint generated always as identity primary key,
  request_id        uuid unique,
  product_id        uuid not null references public.products (id) on delete restrict,
  user_id           uuid references public.profiles (id) on delete set null,
  user_name         text,
  type              public.movement_type not null,
  quantity          int not null check (quantity > 0),
  delta             int not null,
  from_location_id  uuid references public.locations (id) on delete set null,
  to_location_id    uuid references public.locations (id) on delete set null,
  stock_before      int not null,
  stock_after       int not null,
  reason            text,
  notes             text,
  restock_order_id  uuid,
  reverses_id       bigint references public.stock_movements (id),
  created_at        timestamptz not null default now()
);
create index stock_movements_product_idx on public.stock_movements (product_id, created_at desc);
create index stock_movements_created_idx on public.stock_movements (created_at desc);
create index stock_movements_type_idx on public.stock_movements (type, created_at desc);
create index stock_movements_user_idx on public.stock_movements (user_id, created_at desc);
create unique index stock_movements_reverses_key on public.stock_movements (reverses_id) where reverses_id is not null;

-- Movements are append-only.
create or replace function public.immutable_row()
returns trigger language plpgsql as $$
begin
  raise exception '% records cannot be changed or deleted.', tg_table_name using errcode = '42501', hint = 'IMMUTABLE';
end $$;
create trigger stock_movements_immutable before update or delete on public.stock_movements
  for each row execute function public.immutable_row();

-- ---------------------------------------------------------------------------
-- Audit log (append-only)
-- ---------------------------------------------------------------------------
create table public.audit_log (
  id          bigint generated always as identity primary key,
  actor_id    uuid,
  actor_name  text,
  action      text not null,
  entity      text not null,
  entity_id   text,
  summary     text,
  before      jsonb,
  after       jsonb,
  created_at  timestamptz not null default now()
);
create index audit_log_created_idx on public.audit_log (created_at desc);
create index audit_log_entity_idx on public.audit_log (entity, entity_id, created_at desc);
create trigger audit_log_immutable before update or delete on public.audit_log
  for each row execute function public.immutable_row();

create or replace function public.audit_row()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_before jsonb; v_after jsonb; v_changed jsonb; v_label text; v_id text; v_key text;
  v_ignore text[] := array['updated_at', 'barcode_normalized'];
begin
  if tg_op in ('UPDATE', 'DELETE') then v_before := to_jsonb(old); end if;
  if tg_op in ('INSERT', 'UPDATE') then v_after := to_jsonb(new); end if;

  if tg_op = 'UPDATE' then
    -- Only keep changed keys.
    v_changed := '{}'::jsonb;
    for v_key in select jsonb_object_keys(v_after) loop
      if not (v_key = any (v_ignore)) and (v_after -> v_key) is distinct from (v_before -> v_key) then
        v_changed := v_changed || jsonb_build_object(v_key, true);
      end if;
    end loop;
    -- Stock changes on products are audited through stock_movements instead.
    if tg_table_name = 'products' then
      v_changed := v_changed - 'current_stock';
    end if;
    if v_changed = '{}'::jsonb then return null; end if;
    select jsonb_object_agg(k, v_before -> k), jsonb_object_agg(k, v_after -> k)
      into v_before, v_after
      from jsonb_object_keys(v_changed) k;
  end if;

  v_id := coalesce(v_after ->> 'id', v_before ->> 'id', to_jsonb(coalesce(new, old)) ->> 'id');
  v_label := coalesce(to_jsonb(coalesce(new, old)) ->> 'name', to_jsonb(coalesce(new, old)) ->> 'reference', v_id);

  insert into public.audit_log (actor_id, actor_name, action, entity, entity_id, summary, before, after)
  values (
    auth.uid(), coalesce(public.current_user_name(), 'System'),
    lower(tg_op), tg_table_name, v_id,
    format('%s %s %s "%s"%s',
      coalesce(public.current_user_name(), 'System'),
      case tg_op when 'INSERT' then 'created' when 'UPDATE' then 'updated' else 'deleted' end,
      replace(rtrim(tg_table_name, 's'), '_', ' '),
      v_label,
      case when tg_op = 'UPDATE' then ' (' || (select string_agg(k, ', ') from jsonb_object_keys(v_after) k) || ')' else '' end),
    v_before, v_after);
  return null;
end $$;

-- Every stock movement produces an audit record ("Ahmed removed 2 units ...").
create or replace function public.audit_movement()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product text;
  v_verb text;
begin
  select name into v_product from public.products where id = new.product_id;
  v_verb := case new.type
    when 'add' then 'added' when 'remove' then 'removed' when 'transfer' then 'transferred'
    when 'adjust' then 'adjusted' when 'receive' then 'received' when 'initial' then 'set initial stock of'
  end;
  insert into public.audit_log (actor_id, actor_name, action, entity, entity_id, summary, before, after)
  values (
    new.user_id, new.user_name, 'stock.' || new.type, 'products', new.product_id::text,
    format('%s %s %s unit%s %s %s',
      coalesce(new.user_name, 'System'), v_verb,
      case when new.type = 'adjust' then to_char(new.delta, 'SG999999999') else new.quantity::text end,
      case when new.quantity = 1 then '' else 's' end,
      case new.type when 'remove' then 'from' when 'transfer' then 'of' when 'adjust' then 'on' else 'to' end,
      v_product)
      || case when new.reverses_id is not null then format(' (undo of movement #%s)', new.reverses_id) else '' end
      || case when new.reason is not null then format(' — reason: %s', new.reason) else '' end,
    jsonb_build_object('stock', new.stock_before, 'from_location_id', new.from_location_id),
    jsonb_build_object('stock', new.stock_after, 'to_location_id', new.to_location_id, 'movement_id', new.id));
  return null;
end $$;
create trigger stock_movements_audit after insert on public.stock_movements
  for each row execute function public.audit_movement();

-- ---------------------------------------------------------------------------
-- Notifications
-- ---------------------------------------------------------------------------
create table public.notifications (
  id          bigint generated always as identity primary key,
  kind        text not null check (kind in ('low_stock', 'out_of_stock', 'restock_received', 'info')),
  product_id  uuid references public.products (id) on delete cascade,
  title       text not null,
  body        text,
  created_at  timestamptz not null default now()
);
create index notifications_created_idx on public.notifications (created_at desc);

create table public.notification_reads (
  notification_id  bigint not null references public.notifications (id) on delete cascade,
  user_id          uuid not null references public.profiles (id) on delete cascade default auth.uid(),
  read_at          timestamptz not null default now(),
  primary key (notification_id, user_id)
);

-- Fires only when a product *crosses* into low/out of stock (no spam).
create or replace function public.notify_stock_status()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_old text := public.stock_status(old.current_stock, old.minimum_stock);
  v_new text := public.stock_status(new.current_stock, new.minimum_stock);
begin
  if v_new = v_old or not new.active then return null; end if;
  if v_new = 'out_of_stock' then
    insert into public.notifications (kind, product_id, title, body)
    values ('out_of_stock', new.id, format('%s is out of stock.', new.name),
            format('Stock reached %s. Minimum is %s.', new.current_stock, new.minimum_stock));
  elsif v_new = 'low_stock' and v_old = 'in_stock' then
    insert into public.notifications (kind, product_id, title, body)
    values ('low_stock', new.id, format('%s is low on stock.', new.name),
            format('Only %s %s remaining (minimum %s).', new.current_stock,
                   case when new.current_stock = 1 then 'unit' else 'units' end, new.minimum_stock));
  end if;
  return null;
end $$;
create trigger products_notify_stock after update of current_stock, minimum_stock on public.products
  for each row execute function public.notify_stock_status();

-- ---------------------------------------------------------------------------
-- Restock / purchasing
-- ---------------------------------------------------------------------------
create sequence public.restock_reference_seq start 1;

create table public.restock_orders (
  id             uuid primary key default gen_random_uuid(),
  reference      text not null unique default ('PO-' || lpad(nextval('public.restock_reference_seq')::text, 5, '0')),
  supplier_id    uuid references public.suppliers (id) on delete set null,
  status         public.restock_status not null default 'draft',
  expected_date  date,
  notes          text,
  created_by     uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now(),
  ordered_at     timestamptz,
  received_at    timestamptz,
  received_by    uuid references public.profiles (id) on delete set null
);
create index restock_orders_status_idx on public.restock_orders (status, created_at desc);

create table public.restock_items (
  id                 uuid primary key default gen_random_uuid(),
  restock_order_id   uuid not null references public.restock_orders (id) on delete cascade,
  product_id         uuid not null references public.products (id) on delete restrict,
  quantity           int not null check (quantity > 0),
  received_quantity  int not null default 0 check (received_quantity >= 0),
  cost               numeric(14, 3) check (cost >= 0),
  constraint restock_items_unique_product unique (restock_order_id, product_id)
);
create index restock_items_product_idx on public.restock_items (product_id);

-- Status may only be changed through restock_set_status()/restock_receive();
-- items may only be edited while the order is a draft or ordered.
create or replace function public.restock_orders_guard()
returns trigger language plpgsql as $$
begin
  new.updated_at := now();
  if new.status is distinct from old.status and coalesce(current_setting('app.restock_rpc', true), '') <> 'on' then
    raise exception 'Use the status actions to change an order status.' using hint = 'FORBIDDEN';
  end if;
  if old.status in ('received', 'cancelled') and coalesce(current_setting('app.restock_rpc', true), '') <> 'on' then
    raise exception 'This order is closed.' using hint = 'ORDER_CLOSED';
  end if;
  return new;
end $$;
create trigger restock_orders_guard before update on public.restock_orders
  for each row execute function public.restock_orders_guard();

create or replace function public.restock_items_guard()
returns trigger language plpgsql as $$
declare v_status public.restock_status;
begin
  select status into v_status from public.restock_orders
   where id = coalesce(new.restock_order_id, old.restock_order_id);
  if v_status in ('received', 'cancelled') and coalesce(current_setting('app.restock_rpc', true), '') <> 'on' then
    raise exception 'This order is closed.' using hint = 'ORDER_CLOSED';
  end if;
  if tg_op = 'UPDATE' and new.received_quantity <> old.received_quantity
     and coalesce(current_setting('app.restock_rpc', true), '') <> 'on' then
    raise exception 'Use Receive Stock to receive items.' using hint = 'FORBIDDEN';
  end if;
  return coalesce(new, old);
end $$;
create trigger restock_items_guard before insert or update or delete on public.restock_items
  for each row execute function public.restock_items_guard();

-- ---------------------------------------------------------------------------
-- Audit triggers on master data
-- ---------------------------------------------------------------------------
create trigger audit_products after insert or update or delete on public.products for each row execute function public.audit_row();
create trigger audit_categories after insert or update or delete on public.categories for each row execute function public.audit_row();
create trigger audit_locations after insert or update or delete on public.locations for each row execute function public.audit_row();
create trigger audit_suppliers after insert or update or delete on public.suppliers for each row execute function public.audit_row();
create trigger audit_profiles after insert or update or delete on public.profiles for each row execute function public.audit_row();
create trigger audit_settings after update on public.settings for each row execute function public.audit_row();
create trigger audit_restock_orders after insert or update or delete on public.restock_orders for each row execute function public.audit_row();

-- ---------------------------------------------------------------------------
-- Views (security_invoker => RLS of underlying tables applies)
-- ---------------------------------------------------------------------------
create view public.product_overview with (security_invoker = true) as
select
  p.id, p.name, p.sku, p.barcode, p.barcode_format, p.barcode_source, p.barcode_normalized,
  p.category_id, p.image_url, p.current_stock, p.minimum_stock, p.location_id,
  p.purchase_price, p.selling_price, p.supplier_id, p.unit, p.notes, p.active,
  p.created_by, p.created_at, p.updated_at,
  c.name  as category_name,
  lp.path as location_path,
  lp.label as location_label,
  s.name  as supplier_name,
  public.stock_status(p.current_stock, p.minimum_stock) as status,
  (p.current_stock * coalesce(p.purchase_price, 0))::numeric(16, 3) as stock_value
from public.products p
left join public.categories c on c.id = p.category_id
left join public.location_paths lp on lp.id = p.location_id
left join public.suppliers s on s.id = p.supplier_id;

create view public.movement_overview with (security_invoker = true) as
select
  m.*,
  p.name as product_name, p.sku as product_sku, p.barcode as product_barcode, p.unit as product_unit,
  fl.label as from_location, tl.label as to_location
from public.stock_movements m
join public.products p on p.id = m.product_id
left join public.location_paths fl on fl.id = m.from_location_id
left join public.location_paths tl on tl.id = m.to_location_id;

create view public.stock_level_overview with (security_invoker = true) as
select sl.id, sl.product_id, sl.location_id, sl.quantity, sl.updated_at,
       coalesce(lp.label, 'Unassigned') as location_label, lp.path as location_path
from public.stock_levels sl
left join public.location_paths lp on lp.id = sl.location_id;
