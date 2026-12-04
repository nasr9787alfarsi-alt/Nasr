-- =============================================================================
-- Microsoft Excel (Graph API) two-way sync — database side.
--
-- Supabase stays the source of truth. Excel rows are an *inbox*: every row of
-- the workbook's "Stock Transactions" table gets a Transaction ID (uuid) that
-- is also the idempotency key (request_id) of the resulting stock movement,
-- so a row can never be applied twice — not by retries, crashes, concurrent
-- workers or a user copying the row.
--
-- Everything here is executed by the server-side sync worker with the
-- service role. Nothing in this file is callable by browser clients except
-- the read-only status helpers guarded by the excel.manage permission.
-- =============================================================================

-- Actor name for system writers (e.g. "Excel workbook") in audit/movements.
create or replace function public.current_user_name()
returns text language sql stable security definer
set search_path = public, pg_temp as $$
  select coalesce(
    (select coalesce(nullif(name, ''), email, 'Unknown') from public.profiles where id = auth.uid()),
    nullif(current_setting('app.actor_name', true), ''))
$$;

-- ---------------------------------------------------------------------------
-- Connection (singleton). Holds an ENCRYPTED refresh token when delegated
-- auth is used — never exposed to clients (no grants, see excel_status()).
-- ---------------------------------------------------------------------------
create table public.excel_connection (
  id                       int primary key default 1 check (id = 1),
  enabled                  boolean not null default false,
  auth_mode                text check (auth_mode in ('app', 'delegated', 'static')),
  account                  text,
  drive_id                 text,
  item_id                  text,
  workbook_name            text,
  web_url                  text,
  refresh_token_enc        text,
  subscription_id          text,
  subscription_expires_at  timestamptz,
  client_state             text,
  default_user_id          uuid references public.profiles (id) on delete set null,
  settle_seconds           int not null default 8 check (settle_seconds between 0 and 600),
  allow_threshold_edits    boolean not null default true,
  lease_owner              text,
  lease_until              timestamptz,
  sync_requested_at        timestamptz,
  last_run_at              timestamptz,
  last_success_at          timestamptz,
  last_error               text,
  last_error_at            timestamptz,
  consecutive_failures     int not null default 0,
  next_attempt_at          timestamptz,
  lists_hash               text,
  last_full_check_at       timestamptz,
  created_at               timestamptz not null default now(),
  updated_at               timestamptz not null default now()
);
insert into public.excel_connection (id) values (1);

-- Inbox: one row per Excel transaction / new-product row, keyed by the
-- Transaction ID written into the workbook.
create table public.excel_transactions (
  id                 uuid primary key,
  kind               text not null check (kind in ('stock', 'product')),
  raw                jsonb not null,
  fingerprint        text not null,
  status             text not null default 'pending' check (status in ('pending', 'applied', 'rejected')),
  message            text,
  product_id         uuid references public.products (id) on delete set null,
  movement_id        bigint references public.stock_movements (id),
  submitted_by       text,
  submitted_by_user  uuid references public.profiles (id) on delete set null,
  reference          text,
  attempts           int not null default 0,
  writeback_text     text,
  written_back_at    timestamptz,
  created_at         timestamptz not null default now(),
  processed_at       timestamptz
);
create index excel_transactions_status_idx on public.excel_transactions (status, created_at desc);
create index excel_transactions_writeback_idx on public.excel_transactions (created_at) where written_back_at is null and status <> 'pending';
create index excel_transactions_ref_idx on public.excel_transactions (lower(reference)) where reference is not null;

-- Per-product sync version (bumped on any change that is visible in Excel)
-- and the exact values last written to the workbook (loop prevention).
create sequence public.excel_version_seq;
create table public.excel_product_state (
  product_id      uuid primary key references public.products (id) on delete cascade,
  version         bigint not null default nextval('public.excel_version_seq'),
  pushed_version  bigint not null default 0,
  pushed          jsonb,
  pushed_at       timestamptz
);

create or replace function public.excel_bump_product()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  insert into public.excel_product_state (product_id) values (new.id)
  on conflict (product_id) do update set version = nextval('public.excel_version_seq');
  return null;
end $$;
create trigger products_excel_bump after insert or update on public.products
  for each row execute function public.excel_bump_product();

-- Renaming a category/supplier/location changes what Excel shows.
create or replace function public.excel_bump_reference()
returns trigger language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  if new.name is distinct from old.name or (tg_table_name = 'locations' and new.parent_id is distinct from old.parent_id) then
    if tg_table_name = 'categories' then
      update public.excel_product_state s set version = nextval('public.excel_version_seq')
        from public.products p where p.id = s.product_id and p.category_id = new.id;
    elsif tg_table_name = 'suppliers' then
      update public.excel_product_state s set version = nextval('public.excel_version_seq')
        from public.products p where p.id = s.product_id and p.supplier_id = new.id;
    else
      update public.excel_product_state s set version = nextval('public.excel_version_seq')
        from public.products p where p.id = s.product_id and p.location_id is not null;
    end if;
  end if;
  return null;
end $$;
create trigger categories_excel_bump after update on public.categories for each row execute function public.excel_bump_reference();
create trigger suppliers_excel_bump after update on public.suppliers for each row execute function public.excel_bump_reference();
create trigger locations_excel_bump after update on public.locations for each row execute function public.excel_bump_reference();

insert into public.excel_product_state (product_id) select id from public.products;

-- Rows that are complete but still being typed: processed once unchanged for
-- settle_seconds.
create table public.excel_row_seen (
  fingerprint  text primary key,
  first_seen   timestamptz not null default now()
);

create table public.excel_sync_runs (
  id           bigint generated always as identity primary key,
  trigger      text not null,
  started_at   timestamptz not null default now(),
  finished_at  timestamptz,
  ok           boolean,
  stats        jsonb,
  error        text
);
create index excel_sync_runs_started_idx on public.excel_sync_runs (started_at desc);

create table public.excel_issues (
  id              bigint generated always as identity primary key,
  kind            text not null,
  severity        text not null default 'warning' check (severity in ('info', 'warning', 'error')),
  product_id      uuid references public.products (id) on delete cascade,
  transaction_id  uuid references public.excel_transactions (id) on delete cascade,
  message         text not null,
  details         jsonb,
  created_at      timestamptz not null default now(),
  resolved_at     timestamptz,
  resolved_by     uuid references public.profiles (id) on delete set null
);
create index excel_issues_open_idx on public.excel_issues (created_at desc) where resolved_at is null;

-- ---------------------------------------------------------------------------
-- Lease: at most one sync cycle at a time across all workers / instances.
-- ---------------------------------------------------------------------------
create or replace function public.excel_lease_acquire(p_owner text, p_seconds int default 120)
returns boolean language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  update public.excel_connection
     set lease_owner = p_owner, lease_until = now() + make_interval(secs => greatest(p_seconds, 5))
   where id = 1 and (lease_until is null or lease_until < now() or lease_owner = p_owner);
  return found;
end $$;

create or replace function public.excel_lease_release(p_owner text)
returns void language sql security definer
set search_path = public, pg_temp as $$
  update public.excel_connection set lease_owner = null, lease_until = null
   where id = 1 and lease_owner = p_owner
$$;

-- ---------------------------------------------------------------------------
-- Resolution helpers
-- ---------------------------------------------------------------------------
create or replace function public.excel_resolve_location(p_text text)
returns uuid language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare
  v_t text := lower(btrim(p_text));
  v_ids uuid[];
begin
  if v_t is null or v_t = '' then return null; end if;
  select array_agg(id) into v_ids from public.location_paths
   where lower(path) = v_t or lower(label) = v_t;
  if v_ids is null then
    select array_agg(id) into v_ids from public.location_paths where lower(name) = v_t;
  end if;
  if v_ids is null then
    raise exception 'Location "%" not found. Use a location from the list (e.g. "Main Warehouse / Rack A / Shelf 03").', btrim(p_text)
      using hint = 'LOCATION_NOT_FOUND';
  end if;
  if array_length(v_ids, 1) > 1 then
    raise exception 'Location "%" is ambiguous — write the full path.', btrim(p_text) using hint = 'AMBIGUOUS_LOCATION';
  end if;
  return v_ids[1];
end $$;

-- Who submitted the row: email of an active user (or the configured default).
create or replace function public.excel_resolve_user(p_text text)
returns public.profiles language plpgsql stable security definer
set search_path = public, pg_temp as $$
declare
  v public.profiles;
  v_t text := lower(btrim(p_text));
begin
  if v_t is null or v_t = '' then
    select p.* into v from public.profiles p join public.excel_connection c on c.default_user_id = p.id where c.id = 1;
    if v.id is null then
      raise exception 'Submitted By is required (the email of an app user).' using hint = 'SUBMITTER_REQUIRED';
    end if;
  else
    select * into v from public.profiles where lower(email) = v_t;
    if v.id is null then
      raise exception '"%" is not a user of the inventory app. Use your app login email.', btrim(p_text) using hint = 'UNKNOWN_SUBMITTER';
    end if;
  end if;
  if not v.active then
    raise exception 'User % is not active.', v.email using hint = 'INACTIVE_SUBMITTER';
  end if;
  return v;
end $$;

-- Parse integer quantities strictly ("3", 3, "3.0" ok; "2.5", "-1", "abc" not).
create or replace function public.excel_parse_int(p_val jsonb, p_label text, p_min int default 1, p_required boolean default true)
returns int language plpgsql immutable as $$
declare v_txt text; v_num numeric;
begin
  if p_val is null or p_val = 'null'::jsonb or btrim(p_val #>> '{}') = '' then
    if p_required then raise exception '% is required.', p_label using hint = 'INVALID_QUANTITY'; end if;
    return null;
  end if;
  v_txt := btrim(p_val #>> '{}');
  begin
    v_num := v_txt::numeric;
  exception when others then
    raise exception '% must be a whole number (got "%").', p_label, v_txt using hint = 'INVALID_QUANTITY';
  end;
  if v_num <> trunc(v_num) then
    raise exception '% must be a whole number (got %).', p_label, v_txt using hint = 'INVALID_QUANTITY';
  end if;
  if v_num < p_min then
    raise exception '% must be at least %.', p_label, p_min using hint = 'INVALID_QUANTITY';
  end if;
  if v_num > 1000000 then
    raise exception '% is too large.', p_label using hint = 'INVALID_QUANTITY';
  end if;
  return v_num::int;
end $$;

-- ---------------------------------------------------------------------------
-- Register an Excel row in the inbox (idempotent).
-- ---------------------------------------------------------------------------
create or replace function public.excel_register(p_id uuid, p_kind text, p_raw jsonb, p_fingerprint text)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.excel_transactions;
begin
  insert into public.excel_transactions (id, kind, raw, fingerprint, submitted_by, reference)
  values (p_id, p_kind, p_raw, p_fingerprint, nullif(btrim(p_raw ->> 'submitted_by'), ''), nullif(btrim(p_raw ->> 'reference'), ''))
  on conflict (id) do nothing;
  select * into v from public.excel_transactions where id = p_id;
  return v;
end $$;

-- Runs p_body as the submitting user. Errors that mean "this row is invalid"
-- become a rejection; transient errors (deadlock, serialization, timeouts)
-- propagate so the row stays pending and is retried.
create or replace function public._excel_finish(p_id uuid, p_status text, p_message text,
  p_product uuid default null, p_movement bigint default null, p_user uuid default null)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.excel_transactions;
begin
  update public.excel_transactions
     set status = p_status, message = p_message, product_id = coalesce(p_product, product_id),
         movement_id = coalesce(p_movement, movement_id), submitted_by_user = coalesce(p_user, submitted_by_user),
         processed_at = now(), attempts = attempts + 1, written_back_at = null
   where id = p_id returning * into v;
  return v;
end $$;

-- ---------------------------------------------------------------------------
-- Apply a Stock Transactions row (ADD / REMOVE). Exactly once.
-- raw: {code, type, quantity, location, reference, notes, date, submitted_by}
-- ---------------------------------------------------------------------------
create or replace function public.excel_apply_stock(p_id uuid)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_tx public.excel_transactions;
  v_raw jsonb;
  v_user public.profiles;
  v_product public.products;
  v_type text;
  v_qty int;
  v_loc uuid;
  v_ref text;
  v_dup uuid;
  v_res jsonb;
  v_prev_sub text := current_setting('request.jwt.claim.sub', true);
  v_state text; v_msg text;
begin
  select * into v_tx from public.excel_transactions where id = p_id for update;
  if not found then raise exception 'Unknown transaction %', p_id using hint = 'NOT_FOUND'; end if;
  if v_tx.status <> 'pending' or v_tx.kind <> 'stock' then return v_tx; end if;
  v_raw := v_tx.raw;

  begin
    v_type := upper(btrim(coalesce(v_raw ->> 'type', '')));
    v_type := case
      when v_type in ('ADD', 'IN', 'إضافة', 'اضافة', 'ادخال', 'إدخال') then 'ADD'
      when v_type in ('REMOVE', 'OUT', 'سحب', 'صرف', 'إخراج', 'اخراج') then 'REMOVE'
      else v_type end;
    if v_type not in ('ADD', 'REMOVE') then
      raise exception 'Type must be ADD or REMOVE (got "%").', coalesce(nullif(btrim(v_raw ->> 'type'), ''), 'empty')
        using hint = 'INVALID_TYPE';
    end if;
    v_qty := public.excel_parse_int(v_raw -> 'quantity', 'Quantity');
    if nullif(btrim(v_raw ->> 'code'), '') is null then
      raise exception 'Barcode or Part Number is required.' using hint = 'PRODUCT_NOT_FOUND';
    end if;
    v_product := public.find_product_by_code(v_raw ->> 'code');
    if v_product.id is null then
      raise exception 'No product with barcode/part number "%". Add it in the New Products sheet first.', btrim(v_raw ->> 'code')
        using hint = 'PRODUCT_NOT_FOUND';
    end if;
    if not v_product.active then
      raise exception '"%" is archived.', v_product.name using hint = 'PRODUCT_ARCHIVED';
    end if;
    v_loc := public.excel_resolve_location(v_raw ->> 'location');
    v_user := public.excel_resolve_user(v_raw ->> 'submitted_by');

    -- Same reference + product + type + quantity already applied => duplicate row.
    v_ref := nullif(btrim(v_raw ->> 'reference'), '');
    if v_ref is not null then
      select t.id into v_dup from public.excel_transactions t
       where t.id <> p_id and t.kind = 'stock' and t.status = 'applied'
         and lower(t.reference) = lower(v_ref) and t.product_id = v_product.id
         and upper(btrim(t.raw ->> 'type')) = upper(btrim(v_raw ->> 'type'))
         and btrim(t.raw ->> 'quantity') = btrim(v_raw ->> 'quantity')
       limit 1;
      if found then
        raise exception 'Duplicate: reference "%" was already applied for this product (transaction %).', v_ref, left(v_dup::text, 8)
          using hint = 'DUPLICATE_REFERENCE';
      end if;
    end if;

    -- Act as the submitter: their permissions apply and the audit trail names them.
    perform set_config('request.jwt.claim.sub', v_user.id::text, true);
    if not public.has_permission('excel.submit') then
      raise exception '% is not allowed to submit Excel transactions.', v_user.email using hint = 'FORBIDDEN';
    end if;
    perform set_config('app.movement_source', 'excel', true);
    perform set_config('app.movement_reference', coalesce(v_ref, ''), true);
    perform set_config('app.never_negative', 'on', true);

    if v_type = 'ADD' then
      v_res := public.stock_add(v_product.id, v_qty, v_loc, nullif(btrim(v_raw ->> 'notes'), ''), p_id);
    else
      v_res := public.stock_remove(v_product.id, v_qty, v_loc, nullif(btrim(v_raw ->> 'notes'), ''), p_id);
    end if;

    perform set_config('request.jwt.claim.sub', coalesce(v_prev_sub, ''), true);
    perform set_config('app.movement_source', '', true);
    perform set_config('app.movement_reference', '', true);
    perform set_config('app.never_negative', '', true);
    return public._excel_finish(p_id, 'applied',
      format('%s %s %s → stock %s', case when v_type = 'ADD' then 'Added' else 'Removed' end, v_qty, v_product.unit, v_res ->> 'stock_after'),
      v_product.id, (v_res ->> 'id')::bigint, v_user.id);
  exception when others then
    get stacked diagnostics v_state = returned_sqlstate, v_msg = message_text;
    perform set_config('request.jwt.claim.sub', coalesce(v_prev_sub, ''), true);
    perform set_config('app.movement_source', '', true);
    perform set_config('app.movement_reference', '', true);
    perform set_config('app.never_negative', '', true);
    if v_state in ('40001', '40P01', '55P03', '57014', '53300', '08006') then raise; end if;
    return public._excel_finish(p_id, 'rejected', v_msg, v_product.id, null, v_user.id);
  end;
end $$;

-- ---------------------------------------------------------------------------
-- Apply a New Products row.
-- raw: {name, barcode, part_number, category, location, initial_quantity,
--       minimum_stock, critical_stock, unit, supplier, submitted_by}
-- ---------------------------------------------------------------------------
create or replace function public.excel_apply_product(p_id uuid)
returns public.excel_transactions language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_tx public.excel_transactions;
  v_raw jsonb;
  v_user public.profiles;
  v_cat uuid; v_sup uuid; v_loc uuid;
  v_init int; v_min int; v_crit int;
  v_res jsonb;
  v_prev_sub text := current_setting('request.jwt.claim.sub', true);
  v_state text; v_msg text;
begin
  select * into v_tx from public.excel_transactions where id = p_id for update;
  if not found then raise exception 'Unknown transaction %', p_id using hint = 'NOT_FOUND'; end if;
  if v_tx.status <> 'pending' or v_tx.kind <> 'product' then return v_tx; end if;
  v_raw := v_tx.raw;

  begin
    if nullif(btrim(v_raw ->> 'name'), '') is null then
      raise exception 'Product Name is required.' using hint = 'NAME_REQUIRED';
    end if;
    if nullif(btrim(v_raw ->> 'category'), '') is not null then
      select id into v_cat from public.categories where lower(btrim(name)) = lower(btrim(v_raw ->> 'category'));
      if v_cat is null then
        raise exception 'Category "%" does not exist. Choose one from the list.', btrim(v_raw ->> 'category') using hint = 'CATEGORY_NOT_FOUND';
      end if;
    end if;
    if nullif(btrim(v_raw ->> 'supplier'), '') is not null then
      select id into v_sup from public.suppliers where lower(btrim(name)) = lower(btrim(v_raw ->> 'supplier'));
      if v_sup is null then
        raise exception 'Supplier "%" does not exist. Add it in the app first.', btrim(v_raw ->> 'supplier') using hint = 'SUPPLIER_NOT_FOUND';
      end if;
    end if;
    v_loc := public.excel_resolve_location(v_raw ->> 'location');
    v_init := coalesce(public.excel_parse_int(v_raw -> 'initial_quantity', 'Initial Quantity', 0, false), 0);
    v_min := coalesce(public.excel_parse_int(v_raw -> 'minimum_stock', 'Minimum Stock Level', 0, false), 0);
    v_crit := coalesce(public.excel_parse_int(v_raw -> 'critical_stock', 'Critical Stock Level', 0, false), 0);
    if v_crit > v_min and v_min > 0 then
      raise exception 'Critical level (%) must not be above the minimum level (%).', v_crit, v_min using hint = 'INVALID_THRESHOLDS';
    end if;
    v_user := public.excel_resolve_user(v_raw ->> 'submitted_by');

    perform set_config('request.jwt.claim.sub', v_user.id::text, true);
    if not public.has_permission('excel.submit') then
      raise exception '% is not allowed to submit Excel rows.', v_user.email using hint = 'FORBIDDEN';
    end if;
    perform set_config('app.movement_source', 'excel', true);
    v_res := public.product_create(jsonb_build_object(
        'name', btrim(v_raw ->> 'name'),
        'barcode', nullif(btrim(v_raw ->> 'barcode'), ''),
        'barcode_format', case
           when btrim(v_raw ->> 'barcode') ~ '^[0-9]{13}$' then 'ean_13'
           when btrim(v_raw ->> 'barcode') ~ '^[0-9]{12}$' then 'upc_a'
           when btrim(v_raw ->> 'barcode') ~ '^[0-9]{8}$' then 'ean_8'
           when nullif(btrim(v_raw ->> 'barcode'), '') is not null then 'code_128' end,
        'part_number', nullif(btrim(v_raw ->> 'part_number'), ''),
        'category_id', v_cat, 'supplier_id', v_sup, 'location_id', v_loc,
        'minimum_stock', v_min, 'critical_stock', v_crit,
        'unit', coalesce(nullif(btrim(v_raw ->> 'unit'), ''), 'pcs')),
      v_init, p_id);

    perform set_config('request.jwt.claim.sub', coalesce(v_prev_sub, ''), true);
    perform set_config('app.movement_source', '', true);
    return public._excel_finish(p_id, 'applied',
      format('Created "%s"%s', v_res #>> '{product,name}', case when v_init > 0 then format(' with %s in stock', v_init) else '' end),
      (v_res #>> '{product,id}')::uuid, null, v_user.id);
  exception when others then
    get stacked diagnostics v_state = returned_sqlstate, v_msg = message_text;
    perform set_config('request.jwt.claim.sub', coalesce(v_prev_sub, ''), true);
    perform set_config('app.movement_source', '', true);
    if v_state in ('40001', '40P01', '55P03', '57014', '53300', '08006') then raise; end if;
    return public._excel_finish(p_id, 'rejected', v_msg, null, null, v_user.id);
  end;
end $$;

-- ---------------------------------------------------------------------------
-- Threshold edits made in the Inventory sheet. Applied only when the product
-- has not changed in the app since the value was pushed (app wins conflicts).
-- Returns 'applied' | 'conflict' | 'invalid:<message>'.
-- ---------------------------------------------------------------------------
create or replace function public.excel_apply_thresholds(p_product_id uuid, p_minimum int, p_critical int, p_pushed_version bigint)
returns text language plpgsql security definer
set search_path = public, pg_temp as $$
declare
  v_state public.excel_product_state;
  v_product public.products;
begin
  if p_minimum is null or p_minimum < 0 or p_critical is null or p_critical < 0 then
    return 'invalid:Minimum and critical levels must be whole numbers ≥ 0.';
  end if;
  if p_critical > p_minimum and p_minimum > 0 then
    return format('invalid:Critical level (%s) must not be above the minimum level (%s).', p_critical, p_minimum);
  end if;
  v_product := public._lock_product(p_product_id);
  select * into v_state from public.excel_product_state where product_id = p_product_id for update;
  if v_state.version <> p_pushed_version
     and ((v_state.pushed ->> 'Minimum Stock Level')::int is distinct from v_product.minimum_stock
          or (v_state.pushed ->> 'Critical Stock Level')::int is distinct from v_product.critical_stock) then
    return 'conflict';
  end if;
  perform set_config('app.actor_name', 'Excel workbook', true);
  update public.products set minimum_stock = p_minimum, critical_stock = p_critical where id = p_product_id;
  perform set_config('app.actor_name', '', true);
  return 'applied';
end $$;

-- ---------------------------------------------------------------------------
-- Engine helpers (service role)
-- ---------------------------------------------------------------------------
-- What the Inventory sheet should show for each active product, plus the
-- values last pushed (to tell user edits from our own writes).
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
      'unit', p.unit, 'supplier', coalesce(su.name, ''), 'updated_at', p.updated_at)
  ) order by p.name, p.id), '[]'::jsonb)
  from public.products p
  join public.excel_product_state s on s.product_id = p.id
  left join public.categories c on c.id = p.category_id
  left join public.location_paths lp on lp.id = p.location_id
  left join public.suppliers su on su.id = p.supplier_id
  where p.active and (p_ids is null or p.id = any (p_ids))
$$;

-- p_items: [{product_id, version, pushed}] — version is the snapshot version
-- that was written; a newer change keeps the product dirty.
create or replace function public.excel_mark_pushed(p_items jsonb)
returns void language sql security definer
set search_path = public, pg_temp as $$
  update public.excel_product_state s
     set pushed_version = greatest(s.pushed_version, (e ->> 'version')::bigint),
         pushed = e -> 'pushed', pushed_at = now()
    from jsonb_array_elements(p_items) e
   where s.product_id = (e ->> 'product_id')::uuid
$$;

-- Returns the keys that have been seen unchanged for at least p_seconds.
create or replace function public.excel_settle(p_keys text[], p_seconds int)
returns text[] language plpgsql security definer
set search_path = public, pg_temp as $$
declare v text[];
begin
  delete from public.excel_row_seen where first_seen < now() - interval '2 days';
  insert into public.excel_row_seen (fingerprint) select unnest(p_keys) on conflict do nothing;
  select coalesce(array_agg(fingerprint), '{}') into v from public.excel_row_seen
   where fingerprint = any (p_keys) and first_seen <= now() - make_interval(secs => greatest(p_seconds, 0));
  return v;
end $$;

create or replace function public.excel_mark_written(p_items jsonb)
returns void language sql security definer
set search_path = public, pg_temp as $$
  update public.excel_transactions t set writeback_text = e ->> 'text', written_back_at = now()
    from jsonb_array_elements(p_items) e where t.id = (e ->> 'id')::uuid
$$;

-- Dropdown values for the workbook's Lists sheet.
create or replace function public.excel_lists()
returns jsonb language sql stable security definer
set search_path = public, pg_temp as $$
  select jsonb_build_object(
    'locations', coalesce((select jsonb_agg(path order by path) from public.location_paths), '[]'),
    'categories', coalesce((select jsonb_agg(name order by name) from public.categories), '[]'),
    'suppliers', coalesce((select jsonb_agg(name order by name) from public.suppliers), '[]'),
    'units', (select jsonb_agg(u order by u) from (
        select unnest(array['pcs', 'box', 'set', 'm', 'kg', 'l', 'pack', 'roll', 'pair']) u
        union select distinct unit from public.products where active) x),
    'users', coalesce((select jsonb_agg(p.email order by p.email) from public.profiles p
        where p.active and p.email is not null
          and (p.role = 'admin' or exists (select 1 from public.role_permissions rp
               where rp.role = p.role and rp.permission = 'excel.submit' and rp.allowed))), '[]'))
$$;

-- ---------------------------------------------------------------------------
-- Status / recovery helpers for the app (excel.manage)
-- ---------------------------------------------------------------------------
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
    'default_user_id', v.default_user_id,
    'syncing', v.lease_until is not null and v.lease_until > now(),
    'last_run_at', v.last_run_at, 'last_success_at', v.last_success_at,
    'last_error', v.last_error, 'last_error_at', v.last_error_at,
    'consecutive_failures', v.consecutive_failures, 'next_attempt_at', v.next_attempt_at,
    'pending', (select count(*) from public.excel_transactions where status = 'pending'),
    'awaiting_writeback', (select count(*) from public.excel_transactions where status <> 'pending' and written_back_at is null),
    'products_to_push', (select count(*) from public.excel_product_state s join public.products p on p.id = s.product_id
                          where s.version > s.pushed_version),
    'applied_24h', (select count(*) from public.excel_transactions where status = 'applied' and processed_at > now() - interval '24 hours'),
    'rejected_24h', (select count(*) from public.excel_transactions where status = 'rejected' and processed_at > now() - interval '24 hours'),
    'open_issues', (select count(*) from public.excel_issues where resolved_at is null)
  );
end $$;

create or replace function public.excel_update_settings(p_settings jsonb)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_permission('excel.manage');
  update public.excel_connection set
    enabled = coalesce((p_settings ->> 'enabled')::boolean, enabled),
    settle_seconds = coalesce((p_settings ->> 'settle_seconds')::int, settle_seconds),
    allow_threshold_edits = coalesce((p_settings ->> 'allow_threshold_edits')::boolean, allow_threshold_edits),
    default_user_id = case when p_settings ? 'default_user_id' then nullif(p_settings ->> 'default_user_id', '')::uuid else default_user_id end,
    next_attempt_at = null,
    updated_at = now()
  where id = 1;
  insert into public.audit_log (actor_id, actor_name, action, entity, entity_id, summary, after)
  values (auth.uid(), public.current_user_name(), 'update', 'excel_connection', '1',
          format('%s updated Excel sync settings', public.current_user_name()), p_settings);
end $$;

-- Re-queue a rejected row (e.g. after creating the missing product) or force a
-- status write-back. Safe: a rejected row never created a movement.
create or replace function public.excel_retry(p_id uuid)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
declare v public.excel_transactions;
begin
  perform public._require_permission('excel.manage');
  select * into v from public.excel_transactions where id = p_id for update;
  if not found then raise exception 'Not found.' using hint = 'NOT_FOUND'; end if;
  if v.status = 'rejected' then
    update public.excel_transactions set status = 'pending', message = 'Queued for retry', written_back_at = null where id = p_id;
  else
    update public.excel_transactions set written_back_at = null where id = p_id;
  end if;
  update public.excel_connection set sync_requested_at = now(), next_attempt_at = null where id = 1;
end $$;

create or replace function public.excel_resolve_issue(p_id bigint)
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_permission('excel.manage');
  update public.excel_issues set resolved_at = now(), resolved_by = auth.uid() where id = p_id and resolved_at is null;
end $$;

-- Any active user may ask for a sync soon (e.g. after a stock change in the app).
create or replace function public.excel_request_sync()
returns void language plpgsql security definer
set search_path = public, pg_temp as $$
begin
  perform public._require_role('employee');
  update public.excel_connection set sync_requested_at = now() where id = 1 and enabled;
end $$;

-- ---------------------------------------------------------------------------
-- Security
-- ---------------------------------------------------------------------------
revoke all on public.excel_connection, public.excel_transactions, public.excel_product_state,
  public.excel_row_seen, public.excel_sync_runs, public.excel_issues from anon, authenticated;
revoke all on sequence public.excel_version_seq from anon, authenticated;
revoke execute on all functions in schema public from public, anon, authenticated;

alter table public.excel_connection     enable row level security;
alter table public.excel_transactions   enable row level security;
alter table public.excel_product_state  enable row level security;
alter table public.excel_row_seen       enable row level security;
alter table public.excel_sync_runs      enable row level security;
alter table public.excel_issues         enable row level security;

grant select on public.excel_transactions, public.excel_sync_runs, public.excel_issues to authenticated;
create policy excel_transactions_select on public.excel_transactions for select to authenticated using (public.has_permission('excel.manage'));
create policy excel_sync_runs_select on public.excel_sync_runs for select to authenticated using (public.has_permission('excel.manage'));
create policy excel_issues_select on public.excel_issues for select to authenticated using (public.has_permission('excel.manage'));

-- The sync worker uses the service role (bypasses RLS) and needs these.
grant all on public.excel_connection, public.excel_transactions, public.excel_product_state,
  public.excel_row_seen, public.excel_sync_runs, public.excel_issues to service_role;
grant usage on sequence public.excel_version_seq to service_role;
grant execute on function
  public.excel_lease_acquire(text, int), public.excel_lease_release(text),
  public.excel_register(uuid, text, jsonb, text), public.excel_apply_stock(uuid), public.excel_apply_product(uuid),
  public.excel_apply_thresholds(uuid, int, int, bigint), public.expiry_scan(),
  public.excel_inventory_snapshot(uuid[]), public.excel_mark_pushed(jsonb), public.excel_settle(text[], int),
  public.excel_mark_written(jsonb), public.excel_lists()
to service_role;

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
  public.stock_count_lines_view(uuid),
  public.excel_status(),
  public.excel_update_settings(jsonb),
  public.excel_retry(uuid),
  public.excel_resolve_issue(bigint),
  public.excel_request_sync()
to authenticated;
