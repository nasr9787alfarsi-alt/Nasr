-- =============================================================================
-- Digital storekeeper: stores, per-user store access, store-stamped history,
-- offline transaction time, last activity, Oman (Asia/Muscat) day boundaries.
--
-- * A STORE is a top-level location (parent_id is null). Everything below it
--   (zones, racks, shelves, bins) belongs to that store.
-- * Everyone can SEE stock in every store. Stock can only be CHANGED in stores
--   the user is assigned to (admins: all stores; profiles.all_stores = true:
--   all stores). The check lives in _change_level, which every stock change
--   goes through (app, offline replay, undo, transfer, adjust, receive,
--   stock-take apply, Excel).
-- * Existing users keep working: they are given "all stores" here, so access
--   only narrows when an admin assigns specific stores.
-- =============================================================================

-- Day boundaries ("today", daily charts, expiry) follow Oman local time.
-- Timestamps are still stored as absolute instants (timestamptz).
do $$ begin
  execute format('alter database %I set timezone to %L', current_database(), 'Asia/Muscat');
end $$;
set timezone to 'Asia/Muscat';

-- ---------------------------------------------------------------------------
-- Store access
-- ---------------------------------------------------------------------------
alter table public.profiles add column all_stores boolean not null default false;
update public.profiles set all_stores = true where role <> 'admin';

create table public.user_stores (
  user_id     uuid not null references public.profiles (id) on delete cascade,
  store_id    uuid not null references public.locations (id) on delete cascade,
  created_at  timestamptz not null default now(),
  created_by  uuid references public.profiles (id) on delete set null default auth.uid(),
  primary key (user_id, store_id)
);
create index user_stores_store_idx on public.user_stores (store_id);

create or replace function public.user_stores_root_only()
returns trigger language plpgsql as $$
begin
  if (select parent_id from public.locations where id = new.store_id) is not null then
    raise exception 'Only a top-level location (a store) can be assigned.' using hint = 'NOT_A_STORE';
  end if;
  return new;
end $$;
create trigger user_stores_root_only before insert or update on public.user_stores
  for each row execute function public.user_stores_root_only();

-- Store (top-level location) of any location.
create or replace function public.store_of(p_location_id uuid)
returns uuid language sql stable security definer
set search_path = public, pg_temp as $$
  with recursive up as (
    select id, parent_id from public.locations where id = p_location_id
    union all
    select l.id, l.parent_id from public.locations l join up on l.id = up.parent_id
  ) select id from up where parent_id is null limit 1
$$;

create or replace function public.can_use_store(p_store_id uuid)
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select case
    when auth.uid() is null then true                       -- trusted server context (service role, migrations)
    else exists (select 1 from public.profiles p where p.id = auth.uid() and p.active
                   and (p.role = 'admin' or p.all_stores
                        or (p_store_id is not null and exists (select 1 from public.user_stores us
                                                                where us.user_id = p.id and us.store_id = p_store_id))))
  end
$$;

-- Stock with no location ("Unassigned") belongs to no store: only users with
-- access to all stores may change it.
create or replace function public.can_use_location(p_location_id uuid)
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select public.can_use_store(case when p_location_id is null then null else public.store_of(p_location_id) end)
$$;

create or replace function public._require_location_access(p_location_id uuid)
returns void language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare v_name text;
begin
  if public.can_use_location(p_location_id) then return; end if;
  if p_location_id is null then
    raise exception 'Choose a store: this stock is not assigned to any store.'
      using errcode = '42501', hint = 'STORE_REQUIRED';
  end if;
  select name into v_name from public.locations where id = public.store_of(p_location_id);
  raise exception 'You are not authorized to change stock in store "%".', v_name
    using errcode = '42501', hint = 'STORE_FORBIDDEN';
end $$;

-- Stores with the caller's access flag (everyone may see every store).
create or replace function public.my_stores()
returns table (id uuid, name text, code text, can_transact boolean)
language sql stable security definer
set search_path = public, pg_temp as $$
  select l.id, l.name, l.code, public.can_use_store(l.id)
  from public.locations l where l.parent_id is null
  order by l.sort_order, l.name
$$;

-- Admins: any user, "all stores" included. Managers: employees only, specific stores only.
create or replace function public.set_user_stores(p_user_id uuid, p_all_stores boolean, p_store_ids uuid[])
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_target public.profiles;
  v_before jsonb;
begin
  perform public._require_role('manager');
  select * into v_target from public.profiles where id = p_user_id;
  if not found then raise exception 'User not found.' using hint = 'NOT_FOUND'; end if;
  if not public.has_role('admin') and (v_target.role <> 'employee' or coalesce(p_all_stores, false) <> v_target.all_stores) then
    raise exception 'Only an admin can change this.' using errcode = '42501', hint = 'FORBIDDEN';
  end if;
  v_before := jsonb_build_object('all_stores', v_target.all_stores,
    'stores', (select coalesce(jsonb_agg(l.name order by l.name), '[]') from public.user_stores us join public.locations l on l.id = us.store_id where us.user_id = p_user_id));

  update public.profiles set all_stores = coalesce(p_all_stores, false) where id = p_user_id;
  delete from public.user_stores where user_id = p_user_id and store_id <> all (coalesce(p_store_ids, '{}'));
  insert into public.user_stores (user_id, store_id)
  select p_user_id, s from unnest(coalesce(p_store_ids, '{}')) s
  on conflict do nothing;

  insert into public.audit_log (actor_id, actor_name, action, entity, entity_id, summary, before, after)
  values (auth.uid(), public.current_user_name(), 'update', 'user_stores', p_user_id::text,
    format('%s changed store access of %s', public.current_user_name(), coalesce(nullif(v_target.name, ''), v_target.email)),
    v_before,
    jsonb_build_object('all_stores', coalesce(p_all_stores, false),
      'stores', (select coalesce(jsonb_agg(l.name order by l.name), '[]') from public.user_stores us join public.locations l on l.id = us.store_id where us.user_id = p_user_id)));
end $$;

-- ---------------------------------------------------------------------------
-- Every stock change goes through here: enforce store access first.
-- ---------------------------------------------------------------------------
create or replace function public._change_level(p_product_id uuid, p_location_id uuid, p_delta int, p_allow_negative boolean)
returns int language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_qty int;
  v_label text;
begin
  perform public._require_location_access(p_location_id);

  insert into public.stock_levels (product_id, location_id, quantity)
  values (p_product_id, p_location_id, 0)
  on conflict on constraint stock_levels_product_location_key do nothing;

  update public.stock_levels
     set quantity = quantity + p_delta, updated_at = now()
   where product_id = p_product_id and location_id is not distinct from p_location_id
  returning quantity into v_qty;

  if v_qty < 0 and not p_allow_negative then
    select coalesce(label, 'Unassigned') into v_label from public.location_paths where id = p_location_id;
    raise exception 'Not enough stock at %: only % available.', coalesce(v_label, 'Unassigned'), v_qty - p_delta
      using errcode = 'P0001', hint = 'INSUFFICIENT_STOCK';
  end if;

  if v_qty = 0 then
    delete from public.stock_levels sl
     where sl.product_id = p_product_id and sl.location_id is not distinct from p_location_id
       and not exists (select 1 from public.products p where p.id = p_product_id and p.location_id is not distinct from p_location_id);
  end if;
  return v_qty;
end $$;

-- Counting in a store also requires access to it.
create or replace function public.stock_count_lines_guard()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  if new.counted is distinct from old.counted then
    perform public._require_location_access(new.location_id);
  end if;
  return new;
end $$;
create trigger stock_count_lines_guard before update of counted on public.stock_count_lines
  for each row execute function public.stock_count_lines_guard();

-- ---------------------------------------------------------------------------
-- Movements remember their store(s) at the time and, for offline actions,
-- when the technician actually did it (phone clock, informational only —
-- created_at is always the server time).
-- ---------------------------------------------------------------------------
alter table public.stock_movements
  add column from_store_id uuid references public.locations (id) on delete set null,
  add column to_store_id   uuid references public.locations (id) on delete set null,
  add column client_recorded_at timestamptz;

alter table public.stock_movements disable trigger stock_movements_immutable;
update public.stock_movements
   set from_store_id = public.store_of(from_location_id), to_store_id = public.store_of(to_location_id)
 where from_location_id is not null or to_location_id is not null;
alter table public.stock_movements enable trigger stock_movements_immutable;
create index stock_movements_from_store_idx on public.stock_movements (from_store_id, created_at desc);
create index stock_movements_to_store_idx on public.stock_movements (to_store_id, created_at desc);

create or replace function public._record_movement(
  p_request_id uuid, p_product public.products, p_type public.movement_type, p_quantity int, p_delta int,
  p_from uuid, p_to uuid, p_reason text, p_notes text, p_restock_order_id uuid default null, p_reverses_id bigint default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_after int;
  v_row public.stock_movements;
  v_source text := coalesce(nullif(current_setting('app.movement_source', true), ''), 'app');
  v_client timestamptz;
begin
  begin
    v_client := nullif(current_setting('app.client_time', true), '')::timestamptz;
  exception when others then v_client := null;
  end;
  -- Only plausible phone times are kept (not in the future, at most 30 days old).
  if v_client is not null and (v_client > now() + interval '5 minutes' or v_client < now() - interval '30 days') then
    v_client := null;
  end if;

  update public.products set current_stock = current_stock + p_delta
   where id = p_product.id returning current_stock into v_after;

  insert into public.stock_movements (request_id, product_id, user_id, user_name, type, quantity, delta,
    from_location_id, to_location_id, stock_before, stock_after, reason, notes, restock_order_id, reverses_id,
    source, reference, from_store_id, to_store_id, client_recorded_at)
  values (p_request_id, p_product.id, auth.uid(), coalesce(public.current_user_name(), 'System'), p_type, p_quantity, p_delta,
    p_from, p_to, p_product.current_stock, v_after, nullif(btrim(p_reason), ''), nullif(btrim(p_notes), ''),
    p_restock_order_id, p_reverses_id, v_source,
    nullif(btrim(current_setting('app.movement_reference', true)), ''),
    public.store_of(p_from), public.store_of(p_to), v_client)
  returning * into v_row;

  return to_jsonb(v_row) || jsonb_build_object('duplicate', false, 'product_name', p_product.name,
    'minimum_stock', p_product.minimum_stock, 'critical_stock', p_product.critical_stock,
    'status', public.stock_status(v_after, p_product.minimum_stock, p_product.critical_stock));
end $$;

-- add / remove: optional p_client_time (offline queue) and p_store_id (the
-- technician's active store: the location is then chosen inside that store).
-- Old signatures are replaced (same parameter names, so named calls keep working).
drop function public.stock_add(uuid, int, uuid, text, uuid);
drop function public.stock_remove(uuid, int, uuid, text, uuid);

create function public.stock_add(
  p_product_id uuid, p_quantity int, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null, p_client_time timestamptz default null,
  p_store_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_loc uuid;
  v_existing jsonb;
begin
  perform public._require_permission('stock.add');
  perform public._validate_qty(p_quantity);
  v_product := public._lock_product(p_product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;
  if not v_product.active then
    raise exception '"%" is archived.', v_product.name using errcode = 'P0001', hint = 'PRODUCT_ARCHIVED';
  end if;

  if p_location_id is not null then
    v_loc := p_location_id;
  elsif p_store_id is not null then
    -- inside the given store: the product's main location, else where it already is, else the store itself
    v_loc := case when public.store_of(v_product.location_id) = p_store_id then v_product.location_id end;
    if v_loc is null then
      select sl.location_id into v_loc from public.stock_levels sl
       where sl.product_id = v_product.id and public.store_of(sl.location_id) = p_store_id
       order by sl.quantity desc limit 1;
    end if;
    v_loc := coalesce(v_loc, p_store_id);
  else
    v_loc := v_product.location_id;
  end if;
  perform set_config('app.client_time', coalesce(p_client_time::text, ''), true);
  perform public._change_level(v_product.id, v_loc, p_quantity, true);
  return public._record_movement(p_request_id, v_product, 'add', p_quantity, p_quantity, null, v_loc, null, p_notes);
end $$;

create function public.stock_remove(
  p_product_id uuid, p_quantity int, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null, p_client_time timestamptz default null,
  p_store_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_loc uuid;
  v_existing jsonb;
  v_allow boolean := public._allow_negative();
  v_mine int;
begin
  perform public._require_permission('stock.remove');
  perform public._validate_qty(p_quantity);
  v_product := public._lock_product(p_product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;

  if p_location_id is not null then
    v_loc := p_location_id;
  else
    -- Only locations in stores the user may use.
    select sl.location_id into v_loc
      from public.stock_levels sl
     where sl.product_id = v_product.id and sl.quantity >= p_quantity and public.can_use_location(sl.location_id)
       and (p_store_id is null or public.store_of(sl.location_id) = p_store_id)
     order by (sl.location_id is not distinct from v_product.location_id) desc, sl.quantity desc
     limit 1;
    if not found then
      select coalesce(sum(sl.quantity), 0) into v_mine from public.stock_levels sl
       where sl.product_id = v_product.id and public.can_use_location(sl.location_id)
         and (p_store_id is null or public.store_of(sl.location_id) = p_store_id);
      if v_allow and public.can_use_location(v_product.location_id)
         and (p_store_id is null or public.store_of(v_product.location_id) = p_store_id) then
        v_loc := v_product.location_id;
      elsif v_mine >= p_quantity then
        raise exception 'Stock is split across locations — no single location has % units. Choose a location.', p_quantity
          using errcode = 'P0001', hint = 'SPLIT_STOCK';
      elsif v_mine = 0 and v_product.current_stock > 0 then
        if p_store_id is not null then
          raise exception 'None in %. Available in other stores: %.', (select name from public.locations where id = p_store_id),
            (select string_agg(format('%s (%s)', s.name, t.q), ', ' order by t.q desc)
               from (select public.store_of(location_id) sid, sum(quantity) q from public.stock_levels
                      where product_id = v_product.id and quantity > 0 group by 1) t
               left join public.locations s on s.id = t.sid)
            using errcode = 'P0001', hint = 'NOT_IN_THIS_STORE';
        end if;
        raise exception 'None of this item is in your stores (% in other stores).', v_product.current_stock
          using errcode = 'P0001', hint = 'NOT_IN_YOUR_STORES';
      else
        raise exception 'Not enough stock: only % available.', greatest(v_mine, 0)
          using errcode = 'P0001', hint = 'INSUFFICIENT_STOCK';
      end if;
    end if;
  end if;

  perform set_config('app.client_time', coalesce(p_client_time::text, ''), true);
  perform public._change_level(v_product.id, v_loc, -p_quantity, v_allow);
  return public._record_movement(p_request_id, v_product, 'remove', p_quantity, -p_quantity, v_loc, null, null, p_notes);
end $$;

-- ---------------------------------------------------------------------------
-- Views
-- ---------------------------------------------------------------------------
drop view public.movement_overview;
create view public.movement_overview with (security_invoker = true) as
select
  m.*,
  p.name as product_name, p.sku as product_sku, p.barcode as product_barcode, p.unit as product_unit,
  fl.label as from_location, tl.label as to_location,
  p.part_number as product_part_number,
  fs.name as from_store_name, ts.name as to_store_name,
  coalesce(fs.name, ts.name) as store_name
from public.stock_movements m
join public.products p on p.id = m.product_id
left join public.location_paths fl on fl.id = m.from_location_id
left join public.location_paths tl on tl.id = m.to_location_id
left join public.locations fs on fs.id = m.from_store_id
left join public.locations ts on ts.id = m.to_store_id;

create or replace view public.stock_level_overview with (security_invoker = true) as
select sl.id, sl.product_id, sl.location_id, sl.quantity, sl.updated_at,
       coalesce(lp.label, 'Unassigned') as location_label, lp.path as location_path,
       lp.root_id as store_id, s.name as store_name
from public.stock_levels sl
left join public.location_paths lp on lp.id = sl.location_id
left join public.locations s on s.id = lp.root_id;

-- Last add (add / receive / initial) and last removal of each product,
-- ignoring movements that were undone and the undo entries themselves.
create view public.product_last_activity with (security_invoker = true) as
select p.id as product_id,
  la.user_name as last_added_by, la.quantity as last_added_qty, la.store_name as last_added_store, la.created_at as last_added_at,
  lr.user_name as last_removed_by, lr.quantity as last_removed_qty, lr.store_name as last_removed_store, lr.created_at as last_removed_at
from public.products p
left join lateral (
  select m.user_name, m.quantity, s.name as store_name, m.created_at
  from public.stock_movements m left join public.locations s on s.id = m.to_store_id
  where m.product_id = p.id and m.type in ('add', 'receive', 'initial') and m.reverses_id is null
    and not exists (select 1 from public.stock_movements u where u.reverses_id = m.id)
  order by m.id desc limit 1) la on true
left join lateral (
  select m.user_name, m.quantity, s.name as store_name, m.created_at
  from public.stock_movements m left join public.locations s on s.id = m.from_store_id
  where m.product_id = p.id and m.type = 'remove' and m.reverses_id is null
    and not exists (select 1 from public.stock_movements u where u.reverses_id = m.id)
  order by m.id desc limit 1) lr on true;

-- ---------------------------------------------------------------------------
-- Security
-- ---------------------------------------------------------------------------
alter table public.user_stores enable row level security;
revoke all on public.user_stores from anon, authenticated;
grant select on public.user_stores to authenticated;
create policy user_stores_select on public.user_stores for select to authenticated
  using (user_id = auth.uid() or public.has_role('manager'));

revoke execute on function public.store_of(uuid), public.can_use_store(uuid), public.can_use_location(uuid),
  public._require_location_access(uuid), public.my_stores(), public.set_user_stores(uuid, boolean, uuid[]),
  public.stock_add(uuid, int, uuid, text, uuid, timestamptz, uuid), public.stock_remove(uuid, int, uuid, text, uuid, timestamptz, uuid),
  public.user_stores_root_only(), public.stock_count_lines_guard()
  from public, anon;
grant execute on function public.store_of(uuid), public.can_use_store(uuid), public.can_use_location(uuid),
  public.my_stores(), public.set_user_stores(uuid, boolean, uuid[]),
  public.stock_add(uuid, int, uuid, text, uuid, timestamptz, uuid), public.stock_remove(uuid, int, uuid, text, uuid, timestamptz, uuid)
  to authenticated;
grant select on public.movement_overview, public.stock_level_overview, public.product_last_activity to authenticated;
