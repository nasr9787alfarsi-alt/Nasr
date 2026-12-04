-- P2: the Excel workbook becomes the central REPORTING workbook.
--
-- * The database stays the only source of truth. All stock movements are made
--   in the app (scan → ADD/REMOVE), never typed into Excel.
-- * The old Excel input sheets (Stock Transactions / New Products) are turned
--   OFF by default (inbox_enabled = false). Only an admin can switch them back
--   on, and while off every queued row is rejected without touching stock.
-- * Nobody gets "excel.submit" by default any more.
-- * New read-only report data for the workbook: per-store stock, low / out of
--   stock list, per-store summary, last added / removed per item, and the
--   complete, append-only transaction history (cursor + repair state below).

-- ---------------------------------------------------------------------------
-- Connection state
-- ---------------------------------------------------------------------------
alter table public.excel_connection
  add column if not exists inbox_enabled  boolean not null default false,
  add column if not exists history_cursor bigint  not null default 0,
  add column if not exists history_rows   bigint  not null default 0,
  add column if not exists report_hashes  jsonb   not null default '{}'::jsonb,
  add column if not exists site_url       text;

comment on column public.excel_connection.inbox_enabled is
  'Excel input sheets (Stock Transactions / New Products). Off: stock changes only through the app.';
comment on column public.excel_connection.history_cursor is
  'Highest stock_movements.id written to the Transaction History sheet.';

-- ---------------------------------------------------------------------------
-- Excel input is disabled unless an admin enables it.
-- The original apply functions are kept (renamed) and wrapped.
-- ---------------------------------------------------------------------------
alter function public.excel_apply_stock(uuid) rename to _excel_apply_stock_impl;
alter function public.excel_apply_product(uuid) rename to _excel_apply_product_impl;
revoke execute on function public._excel_apply_stock_impl(uuid), public._excel_apply_product_impl(uuid)
  from public, anon, authenticated, service_role;

create or replace function public.excel_apply_stock(p_id uuid)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.excel_transactions;
begin
  if coalesce((select inbox_enabled from public.excel_connection where id = 1), false) then
    return public._excel_apply_stock_impl(p_id);
  end if;
  select * into v from public.excel_transactions where id = p_id for update;
  if not found then raise exception 'Unknown transaction %', p_id using hint = 'NOT_FOUND'; end if;
  if v.status <> 'pending' then return v; end if;
  return public._excel_finish(p_id, 'rejected',
    'Excel input is turned off. Record stock movements in the app (scan → ADD / REMOVE).', null, null, null);
end $$;

create or replace function public.excel_apply_product(p_id uuid)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.excel_transactions;
begin
  if coalesce((select inbox_enabled from public.excel_connection where id = 1), false) then
    return public._excel_apply_product_impl(p_id);
  end if;
  select * into v from public.excel_transactions where id = p_id for update;
  if not found then raise exception 'Unknown transaction %', p_id using hint = 'NOT_FOUND'; end if;
  if v.status <> 'pending' then return v; end if;
  return public._excel_finish(p_id, 'rejected',
    'Excel input is turned off. Create products in the app.', null, null, null);
end $$;

-- Technicians and managers no longer submit through Excel.
update public.role_permissions set allowed = false
 where permission = 'excel.submit' and role in ('employee', 'manager');
update public.permission_defs
   set description = 'Only used when an admin turns on Excel input. Off by default: stock is changed in the app.'
 where key = 'excel.submit';

-- Only an admin may turn Excel input on (excel_update_settings is excel.manage).
create or replace function public.excel_set_inbox(p_enabled boolean)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_role('admin');
  update public.excel_connection set inbox_enabled = p_enabled, updated_at = now() where id = 1;
  insert into public.audit_log (actor_id, actor_name, action, entity, entity_id, summary, after)
  values (auth.uid(), public.current_user_name(), 'update', 'excel_connection', '1',
          format('%s turned Excel input %s', public.current_user_name(), case when p_enabled then 'ON' else 'OFF' end),
          jsonb_build_object('inbox_enabled', p_enabled));
end $$;

-- ---------------------------------------------------------------------------
-- Inventory snapshot: + last added / last removed (who, qty, store, when)
-- ---------------------------------------------------------------------------
create or replace function public.excel_inventory_snapshot(p_ids uuid[] default null)
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(jsonb_agg(jsonb_build_object(
    'product_id', p.id,
    'version', s.version,
    'pushed_version', s.pushed_version,
    'pushed', s.pushed,
    'row', jsonb_build_object(
      'name', p.name, 'barcode', coalesce(p.barcode, ''), 'part_number', coalesce(p.part_number, ''),
      'category', coalesce(c.name, ''), 'location', coalesce(lp.path, ''),
      'quantity', p.current_stock, 'minimum_stock', p.minimum_stock, 'critical_stock', p.critical_stock,
      'unit', p.unit, 'supplier', coalesce(su.name, ''), 'updated_at', p.updated_at,
      'last_added', case when la.last_added_at is null then null else jsonb_build_object(
          'by', la.last_added_by, 'qty', la.last_added_qty, 'store', la.last_added_store, 'at', la.last_added_at) end,
      'last_removed', case when la.last_removed_at is null then null else jsonb_build_object(
          'by', la.last_removed_by, 'qty', la.last_removed_qty, 'store', la.last_removed_store, 'at', la.last_removed_at) end)
  ) order by p.name, p.id), '[]'::jsonb)
  from public.products p
  join public.excel_product_state s on s.product_id = p.id
  left join public.categories c on c.id = p.category_id
  left join public.location_paths lp on lp.id = p.location_id
  left join public.suppliers su on su.id = p.supplier_id
  left join public.product_last_activity la on la.product_id = p.id
  where p.active and (p_ids is null or p.id = any (p_ids))
$$;

-- ---------------------------------------------------------------------------
-- Report tables (rewritten in Excel only when their content changes)
-- ---------------------------------------------------------------------------
create or replace function public.excel_reports()
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  with lv as (
    select sl.product_id, coalesce(s.name, 'Unassigned') as store, sl.quantity
    from public.stock_levels sl
    left join public.location_paths lp on lp.id = sl.location_id
    left join public.locations s on s.id = lp.root_id
    where sl.quantity <> 0
  ), per_store as (
    select product_id, store, sum(quantity)::int as qty from lv group by 1, 2
  )
  select jsonb_build_object(
    'store_stock', coalesce((
      select jsonb_agg(jsonb_build_object(
        'store', ps.store, 'name', p.name, 'barcode', coalesce(p.barcode, ''), 'part_number', coalesce(p.part_number, ''),
        'category', coalesce(c.name, ''), 'quantity', ps.qty, 'unit', p.unit,
        'total', p.current_stock, 'minimum', p.minimum_stock, 'critical', p.critical_stock)
        order by ps.store, p.name, p.id)
      from per_store ps join public.products p on p.id = ps.product_id
      left join public.categories c on c.id = p.category_id
      where p.active), '[]'::jsonb),
    'low_stock', coalesce((
      select jsonb_agg(jsonb_build_object(
        'name', p.name, 'barcode', coalesce(p.barcode, ''), 'part_number', coalesce(p.part_number, ''),
        'quantity', p.current_stock, 'minimum', p.minimum_stock, 'critical', p.critical_stock, 'unit', p.unit,
        'stores', coalesce((select string_agg(ps.store || ': ' || ps.qty, ' · ' order by ps.store)
                             from per_store ps where ps.product_id = p.id and ps.qty > 0), ''),
        'last_removed', case when la.last_removed_at is null then null else jsonb_build_object(
          'by', la.last_removed_by, 'qty', la.last_removed_qty, 'store', la.last_removed_store, 'at', la.last_removed_at) end)
        order by case when p.current_stock <= 0 then 0
                      when p.critical_stock > 0 and p.current_stock <= p.critical_stock then 1 else 2 end, p.name, p.id)
      from public.products p
      left join public.product_last_activity la on la.product_id = p.id
      where p.active and (p.current_stock <= 0
         or (p.critical_stock > 0 and p.current_stock <= p.critical_stock)
         or (p.minimum_stock > 0 and p.current_stock <= p.minimum_stock))), '[]'::jsonb),
    'store_summary', coalesce((
      select jsonb_agg(x order by x ->> 'store') from (
        select jsonb_build_object(
          'store', st.store,
          'items', (select count(*) from per_store ps join public.products p on p.id = ps.product_id
                     where ps.store = st.store and ps.qty > 0 and p.active),
          'quantity', (select coalesce(sum(ps.qty), 0) from per_store ps join public.products p on p.id = ps.product_id
                        where ps.store = st.store and p.active),
          'last_movement', (select max(m.created_at) from public.stock_movements m
                             left join public.locations f on f.id = m.from_store_id
                             left join public.locations t on t.id = m.to_store_id
                             where f.name = st.store or t.name = st.store)) as x
        from (select name as store from public.locations where parent_id is null
              union select store from per_store) st) y), '[]'::jsonb)
  )
$$;

-- ---------------------------------------------------------------------------
-- Transaction History: append-only copy of stock_movements
-- ---------------------------------------------------------------------------
-- Movements after p_after (by id). A movement whose transaction has not
-- committed yet can appear later with a LOWER id; the engine's periodic full
-- check compares every id and repairs the sheet from the first difference.
create or replace function public.excel_history(p_after bigint, p_limit int default 2000)
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(jsonb_agg(jsonb_build_object(
    'id', m.id, 'at', m.created_at, 'type', m.type, 'name', p.name,
    'barcode', coalesce(p.barcode, ''), 'part_number', coalesce(p.part_number, ''),
    'quantity', m.quantity, 'delta', m.delta, 'before', m.stock_before, 'after', m.stock_after, 'unit', p.unit,
    'from_store', coalesce(fs.name, ''), 'from_location', coalesce(fl.path, ''),
    'to_store', coalesce(ts.name, ''), 'to_location', coalesce(tl.path, ''),
    'user', coalesce(m.user_name, ''), 'reference', coalesce(m.reference, ''),
    'notes', coalesce(nullif(concat_ws(' · ', m.reason, m.notes), ''), ''),
    'source', coalesce(m.source, 'app'), 'client_at', m.client_recorded_at, 'reverses', m.reverses_id
  ) order by m.id), '[]'::jsonb)
  from (select * from public.stock_movements where id > p_after order by id limit greatest(1, least(p_limit, 5000))) m
  join public.products p on p.id = m.product_id
  left join public.location_paths fl on fl.id = m.from_location_id
  left join public.location_paths tl on tl.id = m.to_location_id
  left join public.locations fs on fs.id = m.from_store_id
  left join public.locations ts on ts.id = m.to_store_id
$$;

-- All movement ids up to p_upto, in order (used to verify / repair the sheet).
create or replace function public.excel_history_ids(p_upto bigint)
returns bigint[] language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(array_agg(id order by id), '{}') from public.stock_movements where id <= p_upto
$$;

-- What the next cycle has to do, without calling Microsoft (idle cycles skip Graph).
create or replace function public.excel_pending_work()
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'dirty_products', (select count(*) from public.excel_product_state s join public.products p on p.id = s.product_id
                        where s.version > s.pushed_version),
    'max_movement_id', coalesce((select max(id) from public.stock_movements), 0),
    'history_count_upto', (select count(*) from public.stock_movements
                            where id <= (select history_cursor from public.excel_connection where id = 1)),
    'pending_inbox', (select count(*) from public.excel_transactions where status = 'pending' or written_back_at is null))
$$;

-- excel_status(): also report input mode and history progress.
create or replace function public.excel_status()
returns jsonb language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare v public.excel_connection;
begin
  perform public._require_permission('excel.manage');
  select * into v from public.excel_connection where id = 1;
  return jsonb_build_object(
    'enabled', v.enabled, 'auth_mode', v.auth_mode, 'account', v.account,
    'workbook_name', v.workbook_name, 'web_url', v.web_url, 'connected', v.item_id is not null,
    'has_refresh_token', v.refresh_token_enc is not null,
    'subscription_expires_at', v.subscription_expires_at,
    'settle_seconds', v.settle_seconds, 'allow_threshold_edits', v.allow_threshold_edits,
    'inbox_enabled', v.inbox_enabled,
    'default_user_id', v.default_user_id,
    'syncing', v.lease_until is not null and v.lease_until > now(),
    'last_run_at', v.last_run_at, 'last_success_at', v.last_success_at,
    'last_error', v.last_error, 'last_error_at', v.last_error_at,
    'consecutive_failures', v.consecutive_failures, 'next_attempt_at', v.next_attempt_at,
    'pending', (select count(*) from public.excel_transactions where status = 'pending'),
    'awaiting_writeback', (select count(*) from public.excel_transactions where status <> 'pending' and written_back_at is null),
    'products_to_push', (select count(*) from public.excel_product_state s join public.products p on p.id = s.product_id
                          where s.version > s.pushed_version),
    'history_rows', v.history_rows,
    'history_behind', (select count(*) from public.stock_movements where id > v.history_cursor),
    'applied_24h', (select count(*) from public.excel_transactions where status = 'applied' and processed_at > now() - interval '24 hours'),
    'rejected_24h', (select count(*) from public.excel_transactions where status = 'rejected' and processed_at > now() - interval '24 hours'),
    'open_issues', (select count(*) from public.excel_issues where resolved_at is null)
  );
end $$;

-- Any movement (also from another store) should reach the workbook quickly.
create or replace function public.excel_movement_nudge()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  update public.excel_connection set sync_requested_at = now()
   where id = 1 and enabled and (sync_requested_at is null or sync_requested_at < now() - interval '2 seconds');
  return null;
end $$;
drop trigger if exists stock_movements_excel_nudge on public.stock_movements;
create trigger stock_movements_excel_nudge after insert on public.stock_movements
  for each statement execute function public.excel_movement_nudge();

-- ---------------------------------------------------------------------------
-- Security
-- ---------------------------------------------------------------------------
revoke execute on function
  public.excel_apply_stock(uuid), public.excel_apply_product(uuid), public.excel_set_inbox(boolean),
  public.excel_inventory_snapshot(uuid[]), public.excel_reports(), public.excel_history(bigint, int),
  public.excel_history_ids(bigint), public.excel_pending_work(), public.excel_status(), public.excel_movement_nudge()
from public, anon, authenticated;
grant execute on function
  public.excel_apply_stock(uuid), public.excel_apply_product(uuid),
  public.excel_inventory_snapshot(uuid[]), public.excel_reports(), public.excel_history(bigint, int),
  public.excel_history_ids(bigint), public.excel_pending_work()
to service_role;
grant execute on function public.excel_status(), public.excel_set_inbox(boolean) to authenticated;
