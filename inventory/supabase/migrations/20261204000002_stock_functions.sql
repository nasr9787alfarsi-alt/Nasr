-- =============================================================================
-- Transaction-safe stock operations (the ONLY way stock can change)
-- =============================================================================

-- Internal: change quantity at one location. Caller must already hold the
-- product row lock. Returns the new location quantity.
create or replace function public._change_level(p_product_id uuid, p_location_id uuid, p_delta int, p_allow_negative boolean)
returns int language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_qty int;
  v_label text;
begin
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

  -- Tidy up empty non-primary rows.
  if v_qty = 0 then
    delete from public.stock_levels sl
     where sl.product_id = p_product_id and sl.location_id is not distinct from p_location_id
       and not exists (select 1 from public.products p where p.id = p_product_id and p.location_id is not distinct from p_location_id);
  end if;
  return v_qty;
end $$;

create or replace function public._validate_qty(p_quantity int)
returns void language plpgsql immutable as $$
begin
  if p_quantity is null or p_quantity <= 0 then
    raise exception 'Quantity must be greater than zero.' using errcode = 'P0001', hint = 'INVALID_QUANTITY';
  end if;
  if p_quantity > 1000000 then
    raise exception 'Quantity is too large.' using errcode = 'P0001', hint = 'INVALID_QUANTITY';
  end if;
end $$;

-- Locks the product and returns it; raises if missing.
create or replace function public._lock_product(p_product_id uuid)
returns public.products language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.products;
begin
  select * into v from public.products where id = p_product_id for update;
  if not found then
    raise exception 'Product not found.' using errcode = 'P0001', hint = 'PRODUCT_NOT_FOUND';
  end if;
  return v;
end $$;

-- If request_id was already processed, return that movement (idempotency).
create or replace function public._existing_movement(p_request_id uuid)
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select to_jsonb(m) || jsonb_build_object('duplicate', true, 'product_name', p.name)
  from public.stock_movements m join public.products p on p.id = m.product_id
  where m.request_id = p_request_id
$$;

create or replace function public._record_movement(
  p_request_id uuid, p_product public.products, p_type public.movement_type, p_quantity int, p_delta int,
  p_from uuid, p_to uuid, p_reason text, p_notes text, p_restock_order_id uuid default null, p_reverses_id bigint default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_after int;
  v_row public.stock_movements;
begin
  update public.products set current_stock = current_stock + p_delta
   where id = p_product.id returning current_stock into v_after;

  insert into public.stock_movements (request_id, product_id, user_id, user_name, type, quantity, delta,
    from_location_id, to_location_id, stock_before, stock_after, reason, notes, restock_order_id, reverses_id)
  values (p_request_id, p_product.id, auth.uid(), coalesce(public.current_user_name(), 'System'), p_type, p_quantity, p_delta,
    p_from, p_to, p_product.current_stock, v_after, nullif(btrim(p_reason), ''), nullif(btrim(p_notes), ''),
    p_restock_order_id, p_reverses_id)
  returning * into v_row;

  return to_jsonb(v_row) || jsonb_build_object('duplicate', false, 'product_name', p_product.name,
    'minimum_stock', p_product.minimum_stock, 'status', public.stock_status(v_after, p_product.minimum_stock));
end $$;

create or replace function public._allow_negative()
returns boolean language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce((select allow_negative_stock from public.settings where id = 1), false)
$$;

-- ---------------------------------------------------------------------------
-- ADD STOCK  (employee+)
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
  perform public._require_role('employee');
  perform public._validate_qty(p_quantity);
  v_product := public._lock_product(p_product_id);
  if p_request_id is not null then
    v_existing := public._existing_movement(p_request_id);
    if v_existing is not null then return v_existing; end if;
  end if;

  v_loc := coalesce(p_location_id, v_product.location_id);
  perform public._change_level(v_product.id, v_loc, p_quantity, true);
  return public._record_movement(p_request_id, v_product, 'add', p_quantity, p_quantity, null, v_loc, null, p_notes);
end $$;

-- ---------------------------------------------------------------------------
-- REMOVE STOCK  (employee+)
-- Location: explicit, else the primary location if it has enough, else the
-- location holding the most stock.
-- ---------------------------------------------------------------------------
create or replace function public.stock_remove(
  p_product_id uuid, p_quantity int, p_location_id uuid default null,
  p_notes text default null, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_loc uuid;
  v_found boolean := true;
  v_existing jsonb;
  v_allow boolean := public._allow_negative();
begin
  perform public._require_role('employee');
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
    v_found := found;
    if not v_found then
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

-- ---------------------------------------------------------------------------
-- TRANSFER between locations  (manager+)
-- ---------------------------------------------------------------------------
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
  perform public._require_role('manager');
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

  -- A transfer never creates negative stock, whatever the settings.
  v_left := public._change_level(v_product.id, p_from_location_id, -p_quantity, false);
  perform public._change_level(v_product.id, p_to_location_id, p_quantity, false);

  -- Everything moved out of the primary location -> destination becomes primary.
  if v_left = 0 and v_product.location_id is not distinct from p_from_location_id then
    update public.products set location_id = p_to_location_id where id = v_product.id;
    delete from public.stock_levels
     where product_id = v_product.id and location_id is not distinct from p_from_location_id and quantity = 0;
  end if;

  return public._record_movement(p_request_id, v_product, 'transfer', p_quantity, 0, p_from_location_id, p_to_location_id, null, p_notes);
end $$;

-- ---------------------------------------------------------------------------
-- STOCK ADJUSTMENT  (admin only) — e.g. physical count correction
-- ---------------------------------------------------------------------------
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
  perform public._require_role('admin');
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

-- ---------------------------------------------------------------------------
-- UNDO an add/remove (quick-scan mistakes). Own movements within 15 minutes,
-- or any add/remove for managers. Creates a compensating movement.
-- ---------------------------------------------------------------------------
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
  if not public.has_role('manager') and (v_mov.user_id is distinct from auth.uid() or v_mov.created_at < now() - interval '15 minutes') then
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

-- ---------------------------------------------------------------------------
-- CREATE PRODUCT (+ optional initial stock) atomically.
-- p_data: { name, sku, barcode, barcode_format, barcode_source, category_id,
--           image_url, minimum_stock, location_id, purchase_price,
--           selling_price, supplier_id, unit, notes }
-- ---------------------------------------------------------------------------
create or replace function public.product_create(p_data jsonb, p_initial_quantity int default 0, p_request_id uuid default null)
returns jsonb language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_dup record;
  v_norm text;
begin
  if not (public.has_role('manager') or
          (public.has_role('employee') and (select employees_can_create_products from public.settings where id = 1))) then
    perform public._require_role('manager');
  end if;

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

  insert into public.products (name, sku, barcode, barcode_format, barcode_source, category_id, image_url,
    minimum_stock, location_id, purchase_price, selling_price, supplier_id, unit, notes, current_stock)
  values (
    p_data ->> 'name', p_data ->> 'sku', p_data ->> 'barcode', nullif(p_data ->> 'barcode_format', ''),
    coalesce(nullif(p_data ->> 'barcode_source', ''), 'manufacturer'),
    nullif(p_data ->> 'category_id', '')::uuid, nullif(p_data ->> 'image_url', ''),
    coalesce(nullif(p_data ->> 'minimum_stock', '')::int, 0), nullif(p_data ->> 'location_id', '')::uuid,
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

-- Changing the primary location moves the "Unassigned"/empty primary row along.
create or replace function public.product_set_location(p_product_id uuid, p_location_id uuid)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_product public.products;
begin
  perform public._require_role('manager');
  v_product := public._lock_product(p_product_id);
  update public.products set location_id = p_location_id where id = p_product_id;
  delete from public.stock_levels
   where product_id = p_product_id and quantity = 0 and location_id is not distinct from v_product.location_id;
  insert into public.stock_levels (product_id, location_id, quantity) values (p_product_id, p_location_id, 0)
  on conflict on constraint stock_levels_product_location_key do nothing;
end $$;

-- Delete if it has no history, otherwise archive. Admin only.
create or replace function public.product_delete(p_product_id uuid)
returns text language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_role('admin');
  perform public._lock_product(p_product_id);
  if exists (select 1 from public.stock_movements where product_id = p_product_id)
     or exists (select 1 from public.restock_items where product_id = p_product_id) then
    update public.products set active = false where id = p_product_id;
    return 'archived';
  end if;
  delete from public.products where id = p_product_id;
  return 'deleted';
end $$;

-- Give a product without a manufacturer barcode an internal Code 128 code.
-- Never overwrites an existing barcode.
create or replace function public.product_assign_internal_barcode(p_product_id uuid)
returns text language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_product public.products;
  v_code text;
begin
  perform public._require_role('manager');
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

-- ---------------------------------------------------------------------------
-- Restock workflow (manager+)
-- ---------------------------------------------------------------------------
create or replace function public.restock_set_status(p_order_id uuid, p_status public.restock_status)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v_order public.restock_orders;
begin
  perform public._require_role('manager');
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

-- p_items: [{ "item_id": uuid, "quantity": int }]; NULL = receive all remaining.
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
  perform public._require_role('manager');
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

    -- Deterministic per-item idempotency key.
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
-- Search, dashboard & reports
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
    and (p_status is null or po.status = p_status)
    and (p_category_id is null or po.category_id = p_category_id)
    and (p_location_id is null or po.location_id in (select id from locs)
         or exists (select 1 from public.stock_levels sl where sl.product_id = po.id and sl.quantity <> 0 and sl.location_id in (select id from locs)))
    and (q.q is null
         or po.name ilike '%' || q.q || '%'
         or po.sku ilike '%' || q.q || '%'
         or po.barcode ilike '%' || q.q || '%'
         or po.barcode_normalized = public.normalize_barcode(q.q)
         or po.category_name ilike '%' || q.q || '%'
         or po.location_path ilike '%' || q.q || '%'
         or po.supplier_name ilike '%' || q.q || '%')
  order by
    case when q.q is not null and (po.barcode_normalized = public.normalize_barcode(q.q) or lower(po.sku) = lower(q.q)) then 0
         when q.q is not null and po.name ilike q.q || '%' then 1 else 2 end,
    po.name
  limit greatest(least(coalesce(p_limit, 50), 500), 1) offset greatest(coalesce(p_offset, 0), 0)
$$;

create or replace function public.dashboard_summary()
returns jsonb language sql stable
set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'products',     count(*) filter (where active),
    'total_items',  coalesce(sum(current_stock) filter (where active), 0),
    'low_stock',    count(*) filter (where active and public.stock_status(current_stock, minimum_stock) = 'low_stock'),
    'out_of_stock', count(*) filter (where active and public.stock_status(current_stock, minimum_stock) = 'out_of_stock'),
    'inventory_value', coalesce(sum(greatest(current_stock, 0) * coalesce(purchase_price, 0)) filter (where active), 0),
    'priced_products', count(*) filter (where active and purchase_price is not null),
    'movements_today', (select count(*) from public.stock_movements where created_at >= date_trunc('day', now())),
    'removed_today', (select coalesce(sum(quantity), 0) from public.stock_movements where type = 'remove' and created_at >= date_trunc('day', now())),
    'added_today', (select coalesce(sum(quantity), 0) from public.stock_movements where type in ('add', 'receive', 'initial') and created_at >= date_trunc('day', now()))
  )
  from public.products
$$;

create or replace function public.report_top_removed(p_since timestamptz, p_limit int default 20)
returns table (product_id uuid, name text, sku text, barcode text, removed bigint, movements bigint, current_stock int, minimum_stock int)
language sql stable
set search_path = public, pg_temp as $$
  select p.id, p.name, p.sku, p.barcode, sum(m.quantity)::bigint, count(*)::bigint, p.current_stock, p.minimum_stock
  from public.stock_movements m join public.products p on p.id = m.product_id
  where m.type = 'remove' and m.reverses_id is null and m.created_at >= p_since
    and not exists (select 1 from public.stock_movements u where u.reverses_id = m.id)
  group by p.id
  order by 5 desc, 2
  limit greatest(least(coalesce(p_limit, 20), 500), 1)
$$;

create or replace function public.mark_notifications_read(p_ids bigint[] default null)
returns void language sql security definer
set search_path = public, pg_temp as $$
  insert into public.notification_reads (notification_id, user_id)
  select n.id, auth.uid() from public.notifications n
  where auth.uid() is not null and public.has_role('employee')
    and (p_ids is null or n.id = any (p_ids))
  on conflict do nothing
$$;
