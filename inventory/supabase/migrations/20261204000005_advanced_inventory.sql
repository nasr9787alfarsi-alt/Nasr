-- =============================================================================
-- Advanced inventory: part numbers, critical thresholds, expiry dates,
-- configurable permissions, stock-taking, restock recommendations, dashboard
-- analytics, movement source tracking, backups.
-- Additive: existing data and function signatures are preserved.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- Products: part number, critical level, expiry
-- ---------------------------------------------------------------------------
alter table public.products
  add column part_number    text,
  add column critical_stock int not null default 0 check (critical_stock >= 0),
  add column expiry_date    date;
create unique index products_part_number_key on public.products (lower(btrim(part_number)))
  where part_number is not null and btrim(part_number) <> '';
create index products_part_number_trgm on public.products using gin (part_number extensions.gin_trgm_ops);
create index products_expiry_idx on public.products (expiry_date) where expiry_date is not null;

create or replace function public.products_before_write()
returns trigger language plpgsql as $$
begin
  new.updated_at := now();
  new.name := btrim(new.name);
  new.sku := nullif(btrim(new.sku), '');
  new.part_number := nullif(btrim(new.part_number), '');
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

-- Four-level status. Order of precedence: out -> critical -> low -> healthy.
create or replace function public.stock_status(p_current int, p_minimum int, p_critical int)
returns text language sql immutable parallel safe as $$
  select case
    when p_current <= 0 then 'out_of_stock'
    when coalesce(p_critical, 0) > 0 and p_current <= p_critical then 'critical_stock'
    when coalesce(p_minimum, 0) > 0 and p_current <= p_minimum then 'low_stock'
    else 'in_stock' end
$$;

-- ---------------------------------------------------------------------------
-- Settings additions
-- ---------------------------------------------------------------------------
alter table public.settings
  add column expiry_warning_days    int not null default 30 check (expiry_warning_days between 0 and 3650),
  add column backup_retention_days  int not null default 30 check (backup_retention_days between 1 and 3650);

-- ---------------------------------------------------------------------------
-- Configurable permissions. Admins always have every permission; the matrix
-- below configures managers and employees.
-- ---------------------------------------------------------------------------
create table public.permission_defs (
  key          text primary key,
  label        text not null,
  description  text,
  sort_order   int not null default 0
);
insert into public.permission_defs (key, label, description, sort_order) values
  ('stock.add',            'Add stock',                 'Record incoming stock (scanner, app, Excel).', 10),
  ('stock.remove',         'Remove stock',              'Record outgoing stock (scanner, app, Excel).', 20),
  ('stock.transfer',       'Transfer between locations', null, 30),
  ('stock.adjust',         'Adjust stock (corrections)', 'Direct corrections with a mandatory reason.', 40),
  ('stock.undo_any',       'Undo anyone''s movement',   'Everyone may undo their own add/remove within 15 minutes.', 50),
  ('products.create',      'Create products',            null, 60),
  ('products.edit',        'Edit products & thresholds', 'Name, codes, min/critical levels, expiry, prices…', 70),
  ('products.delete',      'Delete / archive products',  null, 80),
  ('locations.manage',     'Manage locations',           null, 90),
  ('suppliers.manage',     'Manage suppliers',           null, 100),
  ('restock.manage',       'Manage restock orders',      'Create, order and receive purchase orders.', 110),
  ('reports.view',         'View reports',               null, 120),
  ('audit.view',           'View audit log',             null, 130),
  ('stock_count.perform',  'Count stock',                'Enter counts in an open stock-take.', 140),
  ('stock_count.manage',   'Start / cancel stock-takes', null, 150),
  ('stock_count.apply',    'Apply stock-take results',   'Posts the differences as adjustments.', 160),
  ('excel.submit',         'Submit Excel transactions',  'Rows in the Excel "Stock Transactions" table signed with this user''s email are accepted.', 170),
  ('excel.manage',         'Manage Excel integration',   null, 180),
  ('backups.manage',       'Manage backups',             null, 190);

create table public.role_permissions (
  role        public.app_role not null check (role <> 'admin'),
  permission  text not null references public.permission_defs (key) on delete cascade,
  allowed     boolean not null default false,
  updated_at  timestamptz not null default now(),
  primary key (role, permission)
);

insert into public.role_permissions (role, permission, allowed)
select r.role, d.key,
  case
    when r.role = 'manager' then d.key not in ('stock.adjust', 'products.delete', 'stock_count.apply', 'excel.manage', 'backups.manage')
    else d.key in ('stock.add', 'stock.remove', 'stock_count.perform', 'excel.submit')
         or (d.key = 'products.create' and (select employees_can_create_products from public.settings where id = 1))
  end
from public.permission_defs d
cross join (values ('manager'::public.app_role), ('employee'::public.app_role)) r(role);

create or replace function public.has_permission(p_key text)
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select case
    when public.current_app_role() is null then false
    when public.current_app_role() = 'admin' then true
    else coalesce((select allowed from public.role_permissions
                    where role = public.current_app_role() and permission = p_key), false)
  end
$$;

create or replace function public._require_permission(p_key text)
returns void language plpgsql stable security definer
set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then
    raise exception 'You must be signed in.' using errcode = '42501', hint = 'NOT_AUTHENTICATED';
  end if;
  if not public.has_permission(p_key) then
    raise exception 'Permission denied: %.', coalesce((select label from public.permission_defs where key = p_key), p_key)
      using errcode = '42501', hint = 'FORBIDDEN';
  end if;
end $$;

create or replace function public.my_permissions()
returns text[] language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(array_agg(key order by sort_order), '{}') from public.permission_defs where public.has_permission(key)
$$;

-- Admin-only matrix update. p_changes: [{role, permission, allowed}]
create or replace function public.set_role_permissions(p_changes jsonb)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare e jsonb;
begin
  perform public._require_role('admin');
  for e in select * from jsonb_array_elements(coalesce(p_changes, '[]')) loop
    if (e ->> 'role') not in ('manager', 'employee') then
      raise exception 'Only manager and employee permissions are configurable.' using hint = 'INVALID_ROLE';
    end if;
    update public.role_permissions set allowed = (e ->> 'allowed')::boolean, updated_at = now()
     where role = (e ->> 'role')::public.app_role and permission = e ->> 'permission'
       and allowed is distinct from (e ->> 'allowed')::boolean;
    if not found and not exists (select 1 from public.role_permissions
       where role = (e ->> 'role')::public.app_role and permission = e ->> 'permission') then
      raise exception 'Unknown permission %.', e ->> 'permission' using hint = 'NOT_FOUND';
    end if;
  end loop;
end $$;

create trigger audit_role_permissions after update on public.role_permissions
  for each row execute function public.audit_row();

-- Keep the legacy settings flag and the matrix in step (both directions).
create or replace function public.sync_products_create_flag()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  if tg_table_name = 'settings' then
    update public.role_permissions set allowed = new.employees_can_create_products, updated_at = now()
     where role = 'employee' and permission = 'products.create' and allowed is distinct from new.employees_can_create_products;
  elsif new.role = 'employee' and new.permission = 'products.create' then
    update public.settings set employees_can_create_products = new.allowed
     where id = 1 and employees_can_create_products is distinct from new.allowed;
  end if;
  return null;
end $$;
create trigger settings_sync_products_create after update of employees_can_create_products on public.settings
  for each row execute function public.sync_products_create_flag();
create trigger role_permissions_sync_flag after update on public.role_permissions
  for each row execute function public.sync_products_create_flag();

-- ---------------------------------------------------------------------------
-- Movement source & external reference (set per transaction by trusted code)
-- ---------------------------------------------------------------------------
alter table public.stock_movements
  add column source    text not null default 'app' check (source in ('app', 'excel', 'stock_count', 'system')),
  add column reference text;
create index stock_movements_source_idx on public.stock_movements (source, created_at desc);

create or replace function public._record_movement(
  p_request_id uuid, p_product public.products, p_type public.movement_type, p_quantity int, p_delta int,
  p_from uuid, p_to uuid, p_reason text, p_notes text, p_restock_order_id uuid default null, p_reverses_id bigint default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_after int;
  v_row public.stock_movements;
  v_source text := coalesce(nullif(current_setting('app.movement_source', true), ''), 'app');
begin
  update public.products set current_stock = current_stock + p_delta
   where id = p_product.id returning current_stock into v_after;

  insert into public.stock_movements (request_id, product_id, user_id, user_name, type, quantity, delta,
    from_location_id, to_location_id, stock_before, stock_after, reason, notes, restock_order_id, reverses_id,
    source, reference)
  values (p_request_id, p_product.id, auth.uid(), coalesce(public.current_user_name(), 'System'), p_type, p_quantity, p_delta,
    p_from, p_to, p_product.current_stock, v_after, nullif(btrim(p_reason), ''), nullif(btrim(p_notes), ''),
    p_restock_order_id, p_reverses_id, v_source,
    nullif(btrim(current_setting('app.movement_reference', true)), ''))
  returning * into v_row;

  return to_jsonb(v_row) || jsonb_build_object('duplicate', false, 'product_name', p_product.name,
    'minimum_stock', p_product.minimum_stock, 'critical_stock', p_product.critical_stock,
    'status', public.stock_status(v_after, p_product.minimum_stock, p_product.critical_stock));
end $$;

-- Trusted callers (Excel sync) can forbid negative stock regardless of settings.
create or replace function public._allow_negative()
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select case when current_setting('app.never_negative', true) = 'on' then false
              else coalesce((select allow_negative_stock from public.settings where id = 1), false) end
$$;

-- ---------------------------------------------------------------------------
-- Stock functions: same behaviour, now permission-driven.
-- ---------------------------------------------------------------------------
create or replace function public.stock_add(
  p_product_id uuid, p_quantity int, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null)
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

  v_loc := coalesce(p_location_id, v_product.location_id);
  perform public._change_level(v_product.id, v_loc, p_quantity, true);
  return public._record_movement(p_request_id, v_product, 'add', p_quantity, p_quantity, null, v_loc, null, p_notes);
end $$;

create or replace function public.stock_remove(
  p_product_id uuid, p_quantity int, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_loc uuid;
  v_existing jsonb;
  v_allow boolean := public._allow_negative();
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
    select sl.location_id into v_loc
      from public.stock_levels sl
     where sl.product_id = v_product.id and sl.quantity >= p_quantity
     order by (sl.location_id is not distinct from v_product.location_id) desc, sl.quantity desc
     limit 1;
    if not found then
      if v_allow then
        v_loc := v_product.location_id;
      elsif v_product.current_stock >= p_quantity then
        raise exception 'Stock is split across locations — no single location has % units. Choose a location.', p_quantity
          using errcode = 'P0001', hint = 'SPLIT_STOCK';
      else
        raise exception 'Not enough stock: only % available.', greatest(v_product.current_stock, 0)
          using errcode = 'P0001', hint = 'INSUFFICIENT_STOCK';
      end if;
    end if;
  end if;

  perform public._change_level(v_product.id, v_loc, -p_quantity, v_allow);
  return public._record_movement(p_request_id, v_product, 'remove', p_quantity, -p_quantity, v_loc, null, null, p_notes);
end $$;

create or replace function public.stock_transfer(
  p_product_id uuid, p_from_location_id uuid, p_to_location_id uuid, p_quantity int,
  p_notes text default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_existing jsonb;
  v_left int;
begin
  perform public._require_permission('stock.transfer');
  perform public._validate_qty(p_quantity);
  if p_from_location_id is not distinct from p_to_location_id then
    raise exception 'Source and destination must be different.' using errcode = 'P0001', hint = 'SAME_LOCATION';
  end if;
  if p_to_location_id is not null and not exists (select 1 from public.locations where id = p_to_location_id) then
    raise exception 'Destination location not found.' using errcode = 'P0001', hint = 'LOCATION_NOT_FOUND';
  end if;
  v_product := public._lock_product(p_product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;

  v_left := public._change_level(v_product.id, p_from_location_id, -p_quantity, false);
  perform public._change_level(v_product.id, p_to_location_id, p_quantity, false);

  if v_left = 0 and v_product.location_id is not distinct from p_from_location_id then
    update public.products set location_id = p_to_location_id where id = v_product.id;
    delete from public.stock_levels
     where product_id = v_product.id and location_id is not distinct from p_from_location_id and quantity = 0;
  end if;

  return public._record_movement(p_request_id, v_product, 'transfer', p_quantity, 0, p_from_location_id, p_to_location_id, null, p_notes);
end $$;

create or replace function public.stock_adjust(
  p_product_id uuid, p_delta int, p_reason text, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_existing jsonb;
  v_loc uuid;
begin
  perform public._require_permission('stock.adjust');
  if p_delta is null or p_delta = 0 then
    raise exception 'Adjustment must not be zero.' using errcode = 'P0001', hint = 'INVALID_QUANTITY';
  end if;
  perform public._validate_qty(abs(p_delta));
  if p_reason is null or btrim(p_reason) = '' then
    raise exception 'A reason is required for adjustments.' using errcode = 'P0001', hint = 'REASON_REQUIRED';
  end if;
  v_product := public._lock_product(p_product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;

  v_loc := coalesce(p_location_id, v_product.location_id);
  perform public._change_level(v_product.id, v_loc, p_delta, public._allow_negative());
  return public._record_movement(p_request_id, v_product, 'adjust', abs(p_delta), p_delta,
    case when p_delta < 0 then v_loc end, case when p_delta > 0 then v_loc end, p_reason, p_notes);
end $$;

create or replace function public.stock_undo(p_movement_id bigint, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_mov public.stock_movements;
  v_product public.products;
  v_existing jsonb;
begin
  perform public._require_role('employee');
  select * into v_mov from public.stock_movements where id = p_movement_id;
  if not found then
    raise exception 'Movement not found.' using errcode = 'P0001', hint = 'NOT_FOUND';
  end if;
  if v_mov.type not in ('add', 'remove') or v_mov.reverses_id is not null then
    raise exception 'Only add/remove movements can be undone.' using errcode = 'P0001', hint = 'CANNOT_UNDO';
  end if;
  if not public.has_permission('stock.undo_any') and (v_mov.user_id is distinct from auth.uid() or v_mov.created_at < now() - interval '15 minutes') then
    raise exception 'You can only undo your own movements within 15 minutes.' using errcode = '42501', hint = 'FORBIDDEN';
  end if;

  v_product := public._lock_product(v_mov.product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;
  if exists (select 1 from public.stock_movements where reverses_id = v_mov.id) then
    raise exception 'This movement was already undone.' using errcode = 'P0001', hint = 'ALREADY_UNDONE';
  end if;

  if v_mov.type = 'add' then
    perform public._change_level(v_product.id, v_mov.to_location_id, -v_mov.quantity, public._allow_negative());
    return public._record_movement(p_request_id, v_product, 'remove', v_mov.quantity, -v_mov.quantity,
      v_mov.to_location_id, null, 'Undo', null, null, v_mov.id);
  else
    perform public._change_level(v_product.id, v_mov.from_location_id, v_mov.quantity, true);
    return public._record_movement(p_request_id, v_product, 'add', v_mov.quantity, v_mov.quantity,
      null, v_mov.from_location_id, 'Undo', null, null, v_mov.id);
  end if;
end $$;

-- p_data adds: part_number, critical_stock, expiry_date
create or replace function public.product_create(p_data jsonb, p_initial_quantity int default 0, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_dup record;
  v_norm text;
begin
  perform public._require_permission('products.create');

  if p_request_id is not null and exists (select 1 from public.stock_movements where request_id = p_request_id) then
    return (select jsonb_build_object('product', to_jsonb(p), 'duplicate', true)
              from public.stock_movements m join public.products p on p.id = m.product_id
             where m.request_id = p_request_id);
  end if;

  v_norm := public.normalize_barcode(p_data ->> 'barcode', p_data ->> 'barcode_format');
  if v_norm is not null then
    select id, name, sku, current_stock into v_dup from public.products where barcode_normalized = v_norm;
    if found then
      raise exception 'This barcode already belongs to "%".', v_dup.name
        using errcode = '23505', hint = 'DUPLICATE_BARCODE',
              detail = jsonb_build_object('id', v_dup.id, 'name', v_dup.name, 'sku', v_dup.sku, 'current_stock', v_dup.current_stock)::text;
    end if;
  end if;
  if nullif(btrim(p_data ->> 'sku'), '') is not null then
    select id, name, sku, current_stock into v_dup from public.products where lower(btrim(sku)) = lower(btrim(p_data ->> 'sku'));
    if found then
      raise exception 'SKU "%" is already used by "%".', v_dup.sku, v_dup.name
        using errcode = '23505', hint = 'DUPLICATE_SKU',
              detail = jsonb_build_object('id', v_dup.id, 'name', v_dup.name, 'sku', v_dup.sku, 'current_stock', v_dup.current_stock)::text;
    end if;
  end if;
  if nullif(btrim(p_data ->> 'part_number'), '') is not null then
    select id, name, sku, part_number, current_stock into v_dup from public.products
     where lower(btrim(part_number)) = lower(btrim(p_data ->> 'part_number'));
    if found then
      raise exception 'Part number "%" is already used by "%".', v_dup.part_number, v_dup.name
        using errcode = '23505', hint = 'DUPLICATE_PART_NUMBER',
              detail = jsonb_build_object('id', v_dup.id, 'name', v_dup.name, 'sku', v_dup.sku, 'current_stock', v_dup.current_stock)::text;
    end if;
  end if;

  insert into public.products (name, sku, part_number, barcode, barcode_format, barcode_source, category_id, image_url,
    minimum_stock, critical_stock, expiry_date, location_id, purchase_price, selling_price, supplier_id, unit, notes, current_stock)
  values (
    p_data ->> 'name', p_data ->> 'sku', p_data ->> 'part_number', p_data ->> 'barcode', nullif(p_data ->> 'barcode_format', ''),
    coalesce(nullif(p_data ->> 'barcode_source', ''), 'manufacturer'),
    nullif(p_data ->> 'category_id', '')::uuid, nullif(p_data ->> 'image_url', ''),
    coalesce(nullif(p_data ->> 'minimum_stock', '')::int, 0), coalesce(nullif(p_data ->> 'critical_stock', '')::int, 0),
    nullif(p_data ->> 'expiry_date', '')::date, nullif(p_data ->> 'location_id', '')::uuid,
    nullif(p_data ->> 'purchase_price', '')::numeric, nullif(p_data ->> 'selling_price', '')::numeric,
    nullif(p_data ->> 'supplier_id', '')::uuid, coalesce(nullif(p_data ->> 'unit', ''), 'pcs'), nullif(p_data ->> 'notes', ''), 0)
  returning * into v_product;

  if coalesce(p_initial_quantity, 0) < 0 then
    raise exception 'Initial quantity cannot be negative.' using errcode = 'P0001', hint = 'INVALID_QUANTITY';
  elsif coalesce(p_initial_quantity, 0) > 0 then
    perform public._validate_qty(p_initial_quantity);
    perform public._change_level(v_product.id, v_product.location_id, p_initial_quantity, true);
    perform public._record_movement(p_request_id, v_product, 'initial', p_initial_quantity, p_initial_quantity,
      null, v_product.location_id, 'Initial stock', null);
  else
    insert into public.stock_levels (product_id, location_id, quantity) values (v_product.id, v_product.location_id, 0)
    on conflict on constraint stock_levels_product_location_key do nothing;
  end if;

  select * into v_product from public.products where id = v_product.id;
  return jsonb_build_object('product', to_jsonb(v_product), 'duplicate', false);
end $$;

create or replace function public.product_set_location(p_product_id uuid, p_location_id uuid)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_product public.products;
begin
  perform public._require_permission('products.edit');
  v_product := public._lock_product(p_product_id);
  update public.products set location_id = p_location_id where id = p_product_id;
  delete from public.stock_levels
   where product_id = p_product_id and quantity = 0 and location_id is not distinct from v_product.location_id;
  insert into public.stock_levels (product_id, location_id, quantity) values (p_product_id, p_location_id, 0)
  on conflict on constraint stock_levels_product_location_key do nothing;
end $$;

create or replace function public.product_delete(p_product_id uuid)
returns text language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_permission('products.delete');
  perform public._lock_product(p_product_id);
  if exists (select 1 from public.stock_movements where product_id = p_product_id)
     or exists (select 1 from public.restock_items where product_id = p_product_id)
     or exists (select 1 from public.stock_count_lines where product_id = p_product_id) then
    update public.products set active = false where id = p_product_id;
    return 'archived';
  end if;
  delete from public.products where id = p_product_id;
  return 'deleted';
end $$;

create or replace function public.product_assign_internal_barcode(p_product_id uuid)
returns text language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_code text;
begin
  perform public._require_permission('products.edit');
  v_product := public._lock_product(p_product_id);
  if v_product.barcode is not null then
    raise exception 'Product already has a barcode (%). Original barcodes are never replaced.', v_product.barcode
      using errcode = 'P0001', hint = 'HAS_BARCODE';
  end if;
  loop
    v_code := 'INV' || lpad(nextval('public.internal_code_seq')::text, 7, '0');
    exit when not exists (select 1 from public.products where barcode_normalized = v_code or lower(sku) = lower(v_code));
  end loop;
  update public.products
     set barcode = v_code, barcode_format = 'code_128', barcode_source = 'internal', sku = coalesce(sku, v_code)
   where id = p_product_id;
  return v_code;
end $$;

-- Find one product by barcode, SKU or part number (exact). Used by Excel and
-- stock-taking. Raises AMBIGUOUS_CODE if different products match.
create or replace function public.find_product_by_code(p_code text)
returns public.products language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare
  v_code text := btrim(p_code);
  v_norm text;
  v_ids uuid[];
  v public.products;
begin
  if v_code is null or v_code = '' then return null; end if;
  v_norm := public.normalize_barcode(v_code);
  select array_agg(distinct id) into v_ids from public.products
   where barcode_normalized = v_norm
      or (v_code ~ '^[0-9]{11}$' and barcode_normalized = public.normalize_barcode('0' || v_code))  -- leading zero lost by a spreadsheet
      or lower(sku) = lower(v_code)
      or lower(part_number) = lower(v_code);
  if v_ids is null then return null; end if;
  if array_length(v_ids, 1) > 1 then
    raise exception 'Code "%" matches more than one product.', v_code using errcode = 'P0001', hint = 'AMBIGUOUS_CODE';
  end if;
  select * into v from public.products where id = v_ids[1];
  return v;
end $$;

-- ---------------------------------------------------------------------------
-- Restock functions: permission-driven
-- ---------------------------------------------------------------------------
create or replace function public.restock_set_status(p_order_id uuid, p_status public.restock_status)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_order public.restock_orders;
begin
  perform public._require_permission('restock.manage');
  select * into v_order from public.restock_orders where id = p_order_id for update;
  if not found then raise exception 'Order not found.' using hint = 'NOT_FOUND'; end if;
  if p_status = 'received' then
    raise exception 'Use Receive Stock to receive an order.' using hint = 'FORBIDDEN';
  end if;
  if v_order.status in ('received', 'cancelled') then
    raise exception 'This order is closed.' using hint = 'ORDER_CLOSED';
  end if;
  if p_status = 'ordered' and not exists (select 1 from public.restock_items where restock_order_id = p_order_id) then
    raise exception 'Add at least one item first.' using hint = 'EMPTY_ORDER';
  end if;
  perform set_config('app.restock_rpc', 'on', true);
  update public.restock_orders
     set status = p_status, ordered_at = case when p_status = 'ordered' then now() else ordered_at end
   where id = p_order_id;
  perform set_config('app.restock_rpc', 'off', true);
end $$;

create or replace function public.restock_receive(
  p_order_id uuid, p_location_id uuid default null, p_items jsonb default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_order public.restock_orders;
  v_item public.restock_items;
  v_qty int;
  v_product public.products;
  v_received int := 0;
  v_req uuid;
  v_loc uuid;
begin
  perform public._require_permission('restock.manage');
  select * into v_order from public.restock_orders where id = p_order_id for update;
  if not found then raise exception 'Order not found.' using hint = 'NOT_FOUND'; end if;
  if v_order.status in ('received', 'cancelled') then
    raise exception 'This order is already %.', v_order.status using hint = 'ORDER_CLOSED';
  end if;

  perform set_config('app.restock_rpc', 'on', true);

  for v_item in select * from public.restock_items where restock_order_id = p_order_id order by product_id loop
    if p_items is null then
      v_qty := v_item.quantity - v_item.received_quantity;
    else
      select coalesce((e ->> 'quantity')::int, 0) into v_qty
        from jsonb_array_elements(p_items) e where (e ->> 'item_id')::uuid = v_item.id;
      v_qty := coalesce(v_qty, 0);
    end if;
    continue when v_qty <= 0;
    perform public._validate_qty(v_qty);

    v_req := case when p_request_id is null then null
                  else (md5(p_request_id::text || v_item.id::text))::uuid end;
    if v_req is not null and exists (select 1 from public.stock_movements where request_id = v_req) then
      continue;
    end if;

    v_product := public._lock_product(v_item.product_id);
    v_loc := coalesce(p_location_id, v_product.location_id);
    perform public._change_level(v_product.id, v_loc, v_qty, true);
    perform public._record_movement(v_req, v_product, 'receive', v_qty, v_qty, null, v_loc,
      'Restock ' || v_order.reference, null, v_order.id);
    update public.restock_items set received_quantity = received_quantity + v_qty where id = v_item.id;
    if v_item.cost is not null then
      update public.products set purchase_price = v_item.cost where id = v_product.id;
    end if;
    v_received := v_received + v_qty;
  end loop;

  if not exists (select 1 from public.restock_items where restock_order_id = p_order_id and received_quantity < quantity) then
    update public.restock_orders set status = 'received', received_at = now(), received_by = auth.uid(),
      ordered_at = coalesce(ordered_at, now()) where id = p_order_id;
    insert into public.notifications (kind, title, body)
    values ('restock_received', format('Restock %s received.', v_order.reference),
            format('%s units added to inventory.', v_received));
  elsif v_order.status = 'draft' then
    update public.restock_orders set status = 'ordered', ordered_at = now() where id = p_order_id;
  end if;

  perform set_config('app.restock_rpc', 'off', true);
  return jsonb_build_object('received_units', v_received,
    'status', (select status from public.restock_orders where id = p_order_id));
end $$;

-- ---------------------------------------------------------------------------
-- Notifications: critical & expiry kinds, critical-aware transitions
-- ---------------------------------------------------------------------------
alter table public.notifications drop constraint notifications_kind_check;
alter table public.notifications add constraint notifications_kind_check
  check (kind in ('low_stock', 'critical_stock', 'out_of_stock', 'restock_received', 'expiry', 'excel_sync', 'info'));

create or replace function public.notify_stock_status()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_old text := public.stock_status(old.current_stock, old.minimum_stock, old.critical_stock);
  v_new text := public.stock_status(new.current_stock, new.minimum_stock, new.critical_stock);
  v_rank_old int := case v_old when 'out_of_stock' then 3 when 'critical_stock' then 2 when 'low_stock' then 1 else 0 end;
  v_rank_new int := case v_new when 'out_of_stock' then 3 when 'critical_stock' then 2 when 'low_stock' then 1 else 0 end;
begin
  -- Only notify when things get worse (no spam when stock recovers or bounces).
  if v_rank_new <= v_rank_old or not new.active then return null; end if;
  if v_new = 'out_of_stock' then
    insert into public.notifications (kind, product_id, title, body)
    values ('out_of_stock', new.id, format('%s is out of stock.', new.name),
            format('Stock reached %s. Minimum is %s.', new.current_stock, new.minimum_stock));
  elsif v_new = 'critical_stock' then
    insert into public.notifications (kind, product_id, title, body)
    values ('critical_stock', new.id, format('%s is critically low.', new.name),
            format('Only %s %s left (critical level %s).', new.current_stock,
                   case when new.current_stock = 1 then 'unit' else 'units' end, new.critical_stock));
  else
    insert into public.notifications (kind, product_id, title, body)
    values ('low_stock', new.id, format('%s is low on stock.', new.name),
            format('Only %s %s remaining (minimum %s).', new.current_stock,
                   case when new.current_stock = 1 then 'unit' else 'units' end, new.minimum_stock));
  end if;
  return null;
end $$;
drop trigger products_notify_stock on public.products;
create trigger products_notify_stock after update of current_stock, minimum_stock, critical_stock on public.products
  for each row execute function public.notify_stock_status();

-- Expiry alerts: once per product per expiry date.
create table public.expiry_alerts (
  product_id   uuid not null references public.products (id) on delete cascade,
  expiry_date  date not null,
  created_at   timestamptz not null default now(),
  primary key (product_id, expiry_date)
);

create or replace function public.expiry_scan()
returns int language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_days int := coalesce((select expiry_warning_days from public.settings where id = 1), 30);
  v_count int;
begin
  with due as (
    insert into public.expiry_alerts (product_id, expiry_date)
    select p.id, p.expiry_date from public.products p
     where p.active and p.expiry_date is not null and p.current_stock > 0
       and p.expiry_date <= current_date + v_days
    on conflict do nothing
    returning product_id, expiry_date)
  insert into public.notifications (kind, product_id, title, body)
  select 'expiry', p.id,
         case when d.expiry_date < current_date then format('%s has expired.', p.name)
              else format('%s expires on %s.', p.name, to_char(d.expiry_date, 'YYYY-MM-DD')) end,
         format('%s %s in stock.', p.current_stock, p.unit)
    from due d join public.products p on p.id = d.product_id;
  get diagnostics v_count = row_count;
  return v_count;
end $$;

-- ---------------------------------------------------------------------------
-- Views (append new columns; status now includes critical)
-- ---------------------------------------------------------------------------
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
  case when p.expiry_date is null then null else (p.expiry_date - current_date) end as days_to_expiry
from public.products p
left join public.categories c on c.id = p.category_id
left join public.location_paths lp on lp.id = p.location_id
left join public.suppliers s on s.id = p.supplier_id;

drop view public.movement_overview;
create view public.movement_overview with (security_invoker = true) as
select
  m.*,
  p.name as product_name, p.sku as product_sku, p.barcode as product_barcode, p.unit as product_unit,
  fl.label as from_location, tl.label as to_location,
  p.part_number as product_part_number
from public.stock_movements m
join public.products p on p.id = m.product_id
left join public.location_paths fl on fl.id = m.from_location_id
left join public.location_paths tl on tl.id = m.to_location_id;

-- ---------------------------------------------------------------------------
-- Search: part numbers too
-- ---------------------------------------------------------------------------
create or replace function public.search_products(
  p_query text default null, p_status text default null, p_category_id uuid default null,
  p_location_id uuid default null, p_include_archived boolean default false,
  p_limit int default 50, p_offset int default 0)
returns setof public.product_overview language sql stable
set search_path = public, pg_temp as $$
  with q as (select nullif(btrim(p_query), '') as q),
  locs as (
    with recursive d as (
      select id from public.locations where id = p_location_id
      union all select l.id from public.locations l join d on l.parent_id = d.id)
    select id from d)
  select po.* from public.product_overview po, q
  where (p_include_archived or po.active)
    and (p_status is null
         or po.status = p_status
         or (p_status = 'attention' and po.status <> 'in_stock')
         or (p_status = 'expiring' and po.days_to_expiry is not null
             and po.days_to_expiry <= coalesce((select expiry_warning_days from public.settings where id = 1), 30)))
    and (p_category_id is null or po.category_id = p_category_id)
    and (p_location_id is null or po.location_id in (select id from locs)
         or exists (select 1 from public.stock_levels sl where sl.product_id = po.id and sl.quantity <> 0 and sl.location_id in (select id from locs)))
    and (q.q is null
         or po.name ilike '%' || q.q || '%'
         or po.sku ilike '%' || q.q || '%'
         or po.part_number ilike '%' || q.q || '%'
         or po.barcode ilike '%' || q.q || '%'
         or po.barcode_normalized = public.normalize_barcode(q.q)
         or po.category_name ilike '%' || q.q || '%'
         or po.location_path ilike '%' || q.q || '%'
         or po.supplier_name ilike '%' || q.q || '%')
  order by
    case when q.q is not null and (po.barcode_normalized = public.normalize_barcode(q.q)
              or lower(po.sku) = lower(q.q) or lower(po.part_number) = lower(q.q)) then 0
         when q.q is not null and po.name ilike q.q || '%' then 1 else 2 end,
    po.name
  limit greatest(least(coalesce(p_limit, 50), 500), 1) offset greatest(coalesce(p_offset, 0), 0)
$$;

-- ---------------------------------------------------------------------------
-- Dashboard
-- ---------------------------------------------------------------------------
create or replace function public.dashboard_summary()
returns jsonb language sql stable
set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'products',     count(*) filter (where active),
    'total_items',  coalesce(sum(current_stock) filter (where active), 0),
    'low_stock',    count(*) filter (where active and public.stock_status(current_stock, minimum_stock, critical_stock) = 'low_stock'),
    'critical_stock', count(*) filter (where active and public.stock_status(current_stock, minimum_stock, critical_stock) = 'critical_stock'),
    'out_of_stock', count(*) filter (where active and current_stock <= 0),
    'inventory_value', coalesce(sum(greatest(current_stock, 0) * coalesce(purchase_price, 0)) filter (where active), 0),
    'priced_products', count(*) filter (where active and purchase_price is not null),
    'movements_today', (select count(*) from public.stock_movements where created_at >= date_trunc('day', now())),
    'removed_today', (select coalesce(sum(quantity), 0) from public.stock_movements where type = 'remove' and created_at >= date_trunc('day', now())),
    'added_today', (select coalesce(sum(quantity), 0) from public.stock_movements where type in ('add', 'receive', 'initial') and created_at >= date_trunc('day', now()))
  )
  from public.products
$$;

-- Filterable analytics for the dashboard. RLS applies (security invoker).
create or replace function public.dashboard_stats(
  p_location_id uuid default null, p_category_id uuid default null, p_days int default 30)
returns jsonb language sql stable
set search_path = public, pg_temp as $$
  with recursive locs as (
    select id from public.locations where id = p_location_id
    union all select l.id from public.locations l join locs on l.parent_id = locs.id),
  days as (select greatest(least(coalesce(p_days, 30), 365), 1) as n),
  prod as (
    select p.*,
      case when p_location_id is null then p.current_stock
           else coalesce((select sum(sl.quantity) from public.stock_levels sl
                           where sl.product_id = p.id and sl.location_id in (select id from locs)), 0)::int end as qty,
      public.stock_status(p.current_stock, p.minimum_stock, p.critical_stock) as status
    from public.products p
    where p.active
      and (p_category_id is null or p.category_id = p_category_id)
      and (p_location_id is null or p.location_id in (select id from locs)
           or exists (select 1 from public.stock_levels sl where sl.product_id = p.id and sl.quantity <> 0
                       and sl.location_id in (select id from locs)))),
  mov as (
    select m.* from public.stock_movements m, days
    where m.created_at >= date_trunc('day', now()) - make_interval(days => days.n - 1)
      and m.product_id in (select id from prod)
      and (p_location_id is null or m.from_location_id in (select id from locs) or m.to_location_id in (select id from locs))),
  series as (
    select d::date as day,
      coalesce(sum(case when m.delta > 0 and m.type <> 'transfer' then m.delta end), 0) as added,
      coalesce(sum(case when m.delta < 0 and m.type <> 'transfer' then -m.delta end), 0) as removed,
      count(m.id) as movements
    from days, generate_series(date_trunc('day', now()) - make_interval(days => days.n - 1), date_trunc('day', now()), interval '1 day') d
    left join mov m on date_trunc('day', m.created_at) = d
    group by d order by d),
  top_used as (
    select p.id, p.name, p.unit, sum(m.quantity) as removed, count(*) as movements
    from mov m join prod p on p.id = m.product_id
    where m.type = 'remove' and m.reverses_id is null
      and not exists (select 1 from public.stock_movements u where u.reverses_id = m.id)
    group by p.id, p.name, p.unit order by 4 desc, 2 limit 8),
  by_category as (
    select coalesce(c.name, 'Uncategorised') as category,
      count(*) filter (where p.status = 'in_stock') as healthy,
      count(*) filter (where p.status = 'low_stock') as low,
      count(*) filter (where p.status = 'critical_stock') as critical,
      count(*) filter (where p.status = 'out_of_stock') as out,
      sum(p.qty) as quantity
    from prod p left join public.categories c on c.id = p.category_id
    group by 1 order by count(*) desc, 1 limit 12)
  select jsonb_build_object(
    'products', (select count(*) from prod),
    'total_quantity', (select coalesce(sum(qty), 0) from prod),
    'healthy', (select count(*) from prod where status = 'in_stock'),
    'low_stock', (select count(*) from prod where status = 'low_stock'),
    'critical_stock', (select count(*) from prod where status = 'critical_stock'),
    'out_of_stock', (select count(*) from prod where status = 'out_of_stock'),
    'expiring_soon', (select count(*) from prod where expiry_date is not null and current_stock > 0
                        and expiry_date <= current_date + coalesce((select expiry_warning_days from public.settings where id = 1), 30)),
    'inventory_value', (select coalesce(sum(greatest(qty, 0) * coalesce(purchase_price, 0)), 0) from prod),
    'days', (select n from days),
    'series', (select coalesce(jsonb_agg(jsonb_build_object('day', day, 'added', added, 'removed', removed, 'movements', movements) order by day), '[]') from series),
    'top_used', (select coalesce(jsonb_agg(to_jsonb(t)), '[]') from top_used t),
    'by_category', (select coalesce(jsonb_agg(to_jsonb(b)), '[]') from by_category b),
    'period_added', (select coalesce(sum(added), 0) from series),
    'period_removed', (select coalesce(sum(removed), 0) from series),
    'period_movements', (select coalesce(sum(movements), 0) from series),
    'movements_by_source', (select coalesce(jsonb_object_agg(source, n), '{}') from (select source, count(*) n from mov group by source) s)
  )
$$;

-- ---------------------------------------------------------------------------
-- Restock recommendations
-- ---------------------------------------------------------------------------
create or replace function public.restock_recommendations(p_days int default 30)
returns table (
  product_id uuid, name text, sku text, part_number text, barcode text, unit text,
  supplier_id uuid, supplier_name text, current_stock int, minimum_stock int, critical_stock int,
  status text, on_order int, removed_in_period int, avg_daily numeric, days_left numeric,
  target_level int, recommended int, purchase_price numeric)
language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare v_days int := greatest(least(coalesce(p_days, 30), 365), 7);
begin
  if not (public.has_permission('restock.manage') or public.has_permission('reports.view')) then
    perform public._require_permission('restock.manage');
  end if;
  return query
  with usage as (
    select m.product_id, sum(m.quantity)::int as removed
    from public.stock_movements m
    where m.type = 'remove' and m.reverses_id is null and m.created_at >= now() - make_interval(days => v_days)
      and not exists (select 1 from public.stock_movements u where u.reverses_id = m.id)
    group by m.product_id),
  open_orders as (
    select i.product_id, sum(i.quantity - i.received_quantity)::int as qty
    from public.restock_items i join public.restock_orders o on o.id = i.restock_order_id
    where o.status in ('draft', 'ordered') group by i.product_id),
  calc as (
    select p.*, s.name as s_name,
      coalesce(u.removed, 0) as removed, coalesce(oo.qty, 0) as on_order_qty,
      round(coalesce(u.removed, 0)::numeric / v_days, 2) as daily
    from public.products p
    left join usage u on u.product_id = p.id
    left join open_orders oo on oo.product_id = p.id
    left join public.suppliers s on s.id = p.supplier_id
    where p.active),
  target as (
    select c.*,
      greatest(c.minimum_stock * 2, c.critical_stock * 3, c.minimum_stock + ceil(c.daily * v_days)::int) as tgt,
      case when c.daily > 0 then round(greatest(c.current_stock, 0) / c.daily, 1) end as dleft
    from calc c)
  select t.id, t.name, t.sku, t.part_number, t.barcode, t.unit, t.supplier_id, t.s_name,
         t.current_stock, t.minimum_stock, t.critical_stock,
         public.stock_status(t.current_stock, t.minimum_stock, t.critical_stock),
         t.on_order_qty, t.removed, t.daily, t.dleft, t.tgt,
         greatest(t.tgt - greatest(t.current_stock, 0) - t.on_order_qty, 0),
         t.purchase_price
  from target t
  where greatest(t.tgt - greatest(t.current_stock, 0) - t.on_order_qty, 0) > 0
    and (public.stock_status(t.current_stock, t.minimum_stock, t.critical_stock) <> 'in_stock'
         or (t.dleft is not null and t.dleft < 14))
  order by case public.stock_status(t.current_stock, t.minimum_stock, t.critical_stock)
             when 'out_of_stock' then 0 when 'critical_stock' then 1 when 'low_stock' then 2 else 3 end,
           t.dleft nulls last, t.name;
end $$;

-- Creates one draft order per supplier. p_items: [{product_id, quantity}]
create or replace function public.restock_create_drafts(p_items jsonb)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_supplier record;
  v_order uuid;
  v_orders jsonb := '[]';
begin
  perform public._require_permission('restock.manage');
  if p_items is null or jsonb_array_length(p_items) = 0 then
    raise exception 'Select at least one product.' using hint = 'EMPTY_ORDER';
  end if;
  for v_supplier in
    select distinct p.supplier_id from jsonb_array_elements(p_items) e
    join public.products p on p.id = (e ->> 'product_id')::uuid
  loop
    insert into public.restock_orders (supplier_id, notes)
    values (v_supplier.supplier_id, 'Created from restock recommendations')
    returning id into v_order;
    insert into public.restock_items (restock_order_id, product_id, quantity, cost)
    select v_order, p.id, sum((e ->> 'quantity')::int), max(p.purchase_price)
      from jsonb_array_elements(p_items) e join public.products p on p.id = (e ->> 'product_id')::uuid
     where p.supplier_id is not distinct from v_supplier.supplier_id and (e ->> 'quantity')::int > 0
     group by p.id;
    v_orders := v_orders || jsonb_build_object('id', v_order,
      'reference', (select reference from public.restock_orders where id = v_order));
  end loop;
  return v_orders;
end $$;

-- ---------------------------------------------------------------------------
-- Stock-taking (cycle counts) & reconciliation
-- ---------------------------------------------------------------------------
create type public.stock_count_status as enum ('open', 'applied', 'cancelled');
create sequence public.stock_count_seq start 1;

create table public.stock_counts (
  id           uuid primary key default gen_random_uuid(),
  reference    text not null unique default ('SC-' || lpad(nextval('public.stock_count_seq')::text, 5, '0')),
  location_id  uuid references public.locations (id) on delete set null,
  category_id  uuid references public.categories (id) on delete set null,
  status       public.stock_count_status not null default 'open',
  blind        boolean not null default true,
  notes        text,
  created_by   uuid references public.profiles (id) on delete set null default auth.uid(),
  created_at   timestamptz not null default now(),
  closed_at    timestamptz,
  closed_by    uuid references public.profiles (id) on delete set null
);
create index stock_counts_status_idx on public.stock_counts (status, created_at desc);

create table public.stock_count_lines (
  id               uuid primary key default gen_random_uuid(),
  count_id         uuid not null references public.stock_counts (id) on delete cascade,
  product_id       uuid not null references public.products (id) on delete restrict,
  location_id      uuid references public.locations (id) on delete restrict,
  expected         int not null,
  counted          int check (counted >= 0),
  counted_by       uuid references public.profiles (id) on delete set null,
  counted_by_name  text,
  counted_at       timestamptz,
  applied_delta    int,
  constraint stock_count_lines_unique unique nulls not distinct (count_id, product_id, location_id)
);
create index stock_count_lines_count_idx on public.stock_count_lines (count_id);

create table public.stock_count_scans (
  request_id  uuid primary key,
  line_id     uuid not null references public.stock_count_lines (id) on delete cascade,
  quantity    int not null,
  created_at  timestamptz not null default now()
);

create trigger audit_stock_counts after insert or update on public.stock_counts
  for each row execute function public.audit_row();

create or replace function public.stock_count_create(p_location_id uuid default null, p_category_id uuid default null,
  p_notes text default null, p_blind boolean default true)
returns uuid language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_id uuid;
begin
  perform public._require_permission('stock_count.manage');
  insert into public.stock_counts (location_id, category_id, notes, blind)
  values (p_location_id, p_category_id, nullif(btrim(p_notes), ''), coalesce(p_blind, true))
  returning id into v_id;

  with recursive locs as (
    select id from public.locations where id = p_location_id
    union all select l.id from public.locations l join locs on l.parent_id = locs.id)
  insert into public.stock_count_lines (count_id, product_id, location_id, expected)
  select v_id, sl.product_id, sl.location_id, sl.quantity
    from public.stock_levels sl join public.products p on p.id = sl.product_id
   where p.active
     and (p_category_id is null or p.category_id = p_category_id)
     and (p_location_id is null or sl.location_id in (select id from locs));
  return v_id;
end $$;

create or replace function public._open_count(p_count_id uuid)
returns public.stock_counts language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.stock_counts;
begin
  select * into v from public.stock_counts where id = p_count_id for update;
  if not found then raise exception 'Stock-take not found.' using hint = 'NOT_FOUND'; end if;
  if v.status <> 'open' then raise exception 'This stock-take is %.', v.status using hint = 'COUNT_CLOSED'; end if;
  return v;
end $$;

-- Set (or clear with NULL) the counted quantity of a line.
create or replace function public.stock_count_set(p_line_id uuid, p_counted int)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_line public.stock_count_lines;
begin
  perform public._require_permission('stock_count.perform');
  select * into v_line from public.stock_count_lines where id = p_line_id;
  if not found then raise exception 'Line not found.' using hint = 'NOT_FOUND'; end if;
  perform public._open_count(v_line.count_id);
  if p_counted is not null and (p_counted < 0 or p_counted > 1000000) then
    raise exception 'Count must be between 0 and 1,000,000.' using hint = 'INVALID_QUANTITY';
  end if;
  update public.stock_count_lines
     set counted = p_counted, counted_by = auth.uid(), counted_by_name = public.current_user_name(),
         counted_at = case when p_counted is null then null else now() end
   where id = p_line_id returning * into v_line;
  return to_jsonb(v_line);
end $$;

-- Scanner-driven counting: +p_quantity to the product's line (idempotent per request id).
create or replace function public.stock_count_scan(p_count_id uuid, p_code text, p_quantity int default 1,
  p_location_id uuid default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_count public.stock_counts;
  v_product public.products;
  v_line public.stock_count_lines;
  v_n int;
  v_loc uuid;
begin
  perform public._require_permission('stock_count.perform');
  v_count := public._open_count(p_count_id);
  if p_request_id is not null and exists (select 1 from public.stock_count_scans where request_id = p_request_id) then
    select l.* into v_line from public.stock_count_lines l join public.stock_count_scans s on s.line_id = l.id
     where s.request_id = p_request_id;
    return to_jsonb(v_line) || jsonb_build_object('duplicate', true,
      'product_name', (select name from public.products where id = v_line.product_id));
  end if;
  if p_quantity is null or p_quantity = 0 or abs(p_quantity) > 1000000 then
    raise exception 'Invalid quantity.' using hint = 'INVALID_QUANTITY';
  end if;
  v_product := public.find_product_by_code(p_code);
  if v_product.id is null then
    raise exception 'No product with code "%".', p_code using hint = 'PRODUCT_NOT_FOUND';
  end if;

  select count(*) into v_n from public.stock_count_lines
   where count_id = p_count_id and product_id = v_product.id
     and (p_location_id is null or location_id is not distinct from p_location_id);
  if v_n > 1 then
    raise exception '"%" is in several locations in this stock-take. Choose the location.', v_product.name
      using hint = 'AMBIGUOUS_LOCATION';
  elsif v_n = 1 then
    select * into v_line from public.stock_count_lines
     where count_id = p_count_id and product_id = v_product.id
       and (p_location_id is null or location_id is not distinct from p_location_id)
     for update;
  else
    v_loc := coalesce(p_location_id, v_count.location_id, v_product.location_id);
    insert into public.stock_count_lines (count_id, product_id, location_id, expected)
    values (p_count_id, v_product.id, v_loc,
      coalesce((select quantity from public.stock_levels where product_id = v_product.id and location_id is not distinct from v_loc), 0))
    returning * into v_line;
  end if;

  if coalesce(v_line.counted, 0) + p_quantity < 0 then
    raise exception 'Count cannot go below zero.' using hint = 'INVALID_QUANTITY';
  end if;
  update public.stock_count_lines
     set counted = coalesce(counted, 0) + p_quantity, counted_by = auth.uid(),
         counted_by_name = public.current_user_name(), counted_at = now()
   where id = v_line.id returning * into v_line;
  if p_request_id is not null then
    insert into public.stock_count_scans (request_id, line_id, quantity) values (p_request_id, v_line.id, p_quantity);
  end if;
  return to_jsonb(v_line) || jsonb_build_object('duplicate', false, 'product_name', v_product.name);
end $$;

-- Posts differences (counted - current quantity at that location) as adjustments.
create or replace function public.stock_count_apply(p_count_id uuid)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_count public.stock_counts;
  v_line public.stock_count_lines;
  v_product public.products;
  v_current int;
  v_delta int;
  v_adjusted int := 0;
  v_net int := 0;
begin
  perform public._require_permission('stock_count.apply');
  v_count := public._open_count(p_count_id);
  perform set_config('app.movement_source', 'stock_count', true);
  perform set_config('app.movement_reference', v_count.reference, true);

  for v_line in select * from public.stock_count_lines where count_id = p_count_id and counted is not null order by product_id loop
    v_product := public._lock_product(v_line.product_id);
    select coalesce(sum(quantity), 0) into v_current from public.stock_levels
     where product_id = v_line.product_id and location_id is not distinct from v_line.location_id;
    v_delta := v_line.counted - v_current;
    if v_delta <> 0 then
      perform public._change_level(v_product.id, v_line.location_id, v_delta, true);
      perform public._record_movement(md5(p_count_id::text || v_line.id::text)::uuid, v_product, 'adjust',
        abs(v_delta), v_delta, case when v_delta < 0 then v_line.location_id end,
        case when v_delta > 0 then v_line.location_id end, 'Stock count ' || v_count.reference, null);
      v_adjusted := v_adjusted + 1;
      v_net := v_net + v_delta;
    end if;
    update public.stock_count_lines set applied_delta = v_delta where id = v_line.id;
  end loop;

  update public.stock_counts set status = 'applied', closed_at = now(), closed_by = auth.uid() where id = p_count_id;
  perform set_config('app.movement_source', '', true);
  perform set_config('app.movement_reference', '', true);
  return jsonb_build_object('adjusted_lines', v_adjusted, 'net_change', v_net, 'reference', v_count.reference);
end $$;

create or replace function public.stock_count_cancel(p_count_id uuid)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_permission('stock_count.manage');
  perform public._open_count(p_count_id);
  update public.stock_counts set status = 'cancelled', closed_at = now(), closed_by = auth.uid() where id = p_count_id;
end $$;

-- Lines with live "current" quantity for review (blind counts hide expected
-- from people who cannot apply).
create or replace function public.stock_count_lines_view(p_count_id uuid)
returns table (id uuid, product_id uuid, product_name text, sku text, part_number text, barcode text, unit text,
  location_id uuid, location_label text, expected int, current_qty int, counted int, difference int,
  counted_by_name text, counted_at timestamptz, applied_delta int)
language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare
  v_count public.stock_counts;
  v_show boolean;
begin
  if not (public.has_permission('stock_count.perform') or public.has_permission('stock_count.manage')) then
    perform public._require_permission('stock_count.perform');
  end if;
  select * into v_count from public.stock_counts where stock_counts.id = p_count_id;
  if not found then raise exception 'Stock-take not found.' using hint = 'NOT_FOUND'; end if;
  v_show := not v_count.blind or v_count.status <> 'open'
            or public.has_permission('stock_count.apply') or public.has_permission('stock_count.manage');
  return query
  select l.id, l.product_id, p.name, p.sku, p.part_number, p.barcode, p.unit, l.location_id,
         coalesce(lp.label, 'Unassigned'),
         case when v_show then l.expected end,
         case when v_show then coalesce((select sum(sl.quantity) from public.stock_levels sl
                where sl.product_id = l.product_id and sl.location_id is not distinct from l.location_id), 0)::int end,
         l.counted,
         case when v_show and l.counted is not null then
           l.counted - coalesce((select sum(sl.quantity) from public.stock_levels sl
                where sl.product_id = l.product_id and sl.location_id is not distinct from l.location_id), 0)::int end,
         l.counted_by_name, l.counted_at, l.applied_delta
  from public.stock_count_lines l
  join public.products p on p.id = l.product_id
  left join public.location_paths lp on lp.id = l.location_id
  where l.count_id = p_count_id
  order by lp.path nulls first, p.name;
end $$;

-- ---------------------------------------------------------------------------
-- Backups (files go to the private "backups" storage bucket)
-- ---------------------------------------------------------------------------
create table public.backup_runs (
  id           bigint generated always as identity primary key,
  started_at   timestamptz not null default now(),
  finished_at  timestamptz,
  ok           boolean,
  path         text,
  size_bytes   bigint,
  row_counts   jsonb,
  error        text,
  triggered_by text
);

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('backups', 'backups', false, 524288000, null)
on conflict (id) do nothing;

-- ---------------------------------------------------------------------------
-- Security for the new objects
-- ---------------------------------------------------------------------------
revoke all on public.permission_defs, public.role_permissions, public.expiry_alerts,
  public.stock_counts, public.stock_count_lines, public.stock_count_scans, public.backup_runs from anon, authenticated;
revoke all on sequence public.stock_count_seq from anon, authenticated;
revoke execute on all functions in schema public from public, anon, authenticated;

alter table public.permission_defs    enable row level security;
alter table public.role_permissions   enable row level security;
alter table public.expiry_alerts      enable row level security;
alter table public.stock_counts       enable row level security;
alter table public.stock_count_lines  enable row level security;
alter table public.stock_count_scans  enable row level security;
alter table public.backup_runs        enable row level security;

grant select on public.permission_defs, public.role_permissions to authenticated;
create policy permission_defs_select on public.permission_defs for select to authenticated using (public.has_role('employee'));
create policy role_permissions_select on public.role_permissions for select to authenticated using (public.has_role('employee'));

grant select on public.stock_counts, public.stock_count_lines to authenticated;
create policy stock_counts_select on public.stock_counts for select to authenticated
  using (public.has_permission('stock_count.perform') or public.has_permission('stock_count.manage'));
-- Lines (with expected quantities) only through stock_count_lines_view for counters;
-- managers/appliers may read them directly.
create policy stock_count_lines_select on public.stock_count_lines for select to authenticated
  using (public.has_permission('stock_count.manage') or public.has_permission('stock_count.apply'));

grant select on public.backup_runs to authenticated;
create policy backup_runs_select on public.backup_runs for select to authenticated using (public.has_permission('backups.manage'));

-- Products: new editable columns; permission-driven policies everywhere.
grant update (part_number, critical_stock, expiry_date) on public.products to authenticated;
drop policy products_update on public.products;
create policy products_update on public.products for update to authenticated
  using (public.has_permission('products.edit')) with check (public.has_permission('products.edit'));

drop policy locations_insert on public.locations;
drop policy locations_update on public.locations;
create policy locations_insert on public.locations for insert to authenticated with check (public.has_permission('locations.manage'));
create policy locations_update on public.locations for update to authenticated
  using (public.has_permission('locations.manage')) with check (public.has_permission('locations.manage'));

drop policy suppliers_insert on public.suppliers;
drop policy suppliers_update on public.suppliers;
create policy suppliers_insert on public.suppliers for insert to authenticated with check (public.has_permission('suppliers.manage'));
create policy suppliers_update on public.suppliers for update to authenticated
  using (public.has_permission('suppliers.manage')) with check (public.has_permission('suppliers.manage'));

drop policy audit_select on public.audit_log;
create policy audit_select on public.audit_log for select to authenticated using (public.has_permission('audit.view'));

drop policy restock_orders_select on public.restock_orders;
drop policy restock_orders_insert on public.restock_orders;
drop policy restock_orders_update on public.restock_orders;
drop policy restock_orders_delete on public.restock_orders;
drop policy restock_items_select on public.restock_items;
drop policy restock_items_insert on public.restock_items;
drop policy restock_items_update on public.restock_items;
drop policy restock_items_delete on public.restock_items;
create policy restock_orders_select on public.restock_orders for select to authenticated using (public.has_permission('restock.manage'));
create policy restock_orders_insert on public.restock_orders for insert to authenticated with check (public.has_permission('restock.manage') and status = 'draft');
create policy restock_orders_update on public.restock_orders for update to authenticated using (public.has_permission('restock.manage')) with check (public.has_permission('restock.manage'));
create policy restock_orders_delete on public.restock_orders for delete to authenticated using (public.has_permission('restock.manage') and status = 'draft');
create policy restock_items_select on public.restock_items for select to authenticated using (public.has_permission('restock.manage'));
create policy restock_items_insert on public.restock_items for insert to authenticated with check (public.has_permission('restock.manage'));
create policy restock_items_update on public.restock_items for update to authenticated using (public.has_permission('restock.manage')) with check (public.has_permission('restock.manage'));
create policy restock_items_delete on public.restock_items for delete to authenticated using (public.has_permission('restock.manage'));

drop policy "staff upload product images" on storage.objects;
drop policy "staff update product images" on storage.objects;
create policy "staff upload product images" on storage.objects for insert to authenticated
  with check (bucket_id = 'product-images' and (public.has_permission('products.create') or public.has_permission('products.edit')));
create policy "staff update product images" on storage.objects for update to authenticated
  using (bucket_id = 'product-images' and public.has_permission('products.edit'));

grant update (expiry_warning_days, backup_retention_days) on public.settings to authenticated;
grant select on public.movement_overview to authenticated;

grant execute on function
  public.role_rank(public.app_role),
  public.current_app_role(),
  public.has_role(public.app_role),
  public.current_user_name(),
  public.normalize_barcode(text, text),
  public.stock_status(int, int),
  public.stock_status(int, int, int),
  public.has_permission(text),
  public.my_permissions(),
  public.set_role_permissions(jsonb),
  public.stock_add(uuid, int, uuid, text, uuid),
  public.stock_remove(uuid, int, uuid, text, uuid),
  public.stock_transfer(uuid, uuid, uuid, int, text, uuid),
  public.stock_adjust(uuid, int, text, uuid, text, uuid),
  public.stock_undo(bigint, uuid),
  public.product_create(jsonb, int, uuid),
  public.product_set_location(uuid, uuid),
  public.product_delete(uuid),
  public.product_assign_internal_barcode(uuid),
  public.restock_set_status(uuid, public.restock_status),
  public.restock_receive(uuid, uuid, jsonb, uuid),
  public.restock_recommendations(int),
  public.restock_create_drafts(jsonb),
  public.search_products(text, text, uuid, uuid, boolean, int, int),
  public.find_product_by_code(text),
  public.dashboard_summary(),
  public.dashboard_stats(uuid, uuid, int),
  public.report_top_removed(timestamptz, int),
  public.mark_notifications_read(bigint[]),
  public.expiry_scan(),
  public.stock_count_create(uuid, uuid, text, boolean),
  public.stock_count_set(uuid, int),
  public.stock_count_scan(uuid, text, int, uuid, uuid),
  public.stock_count_apply(uuid),
  public.stock_count_cancel(uuid),
  public.stock_count_lines_view(uuid)
to authenticated;
