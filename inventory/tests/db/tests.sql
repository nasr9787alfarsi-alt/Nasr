-- SQL test-suite: permissions, stock maths, integrity, audit.
\set ON_ERROR_STOP 1
set client_min_messages = notice;
\o /dev/null

create schema test;
grant usage on schema test to authenticated, anon;

create function test.ok(cond boolean, label text) returns void language plpgsql as $$
begin
  if cond is not true then raise exception 'FAIL: %', label; end if;
  raise notice 'PASS: %', label;
end $$;

-- Runs SQL that must fail; checks the error hint (or SQLSTATE when hint is null).
create function test.fails(p_sql text, p_expect text, label text) returns void language plpgsql as $$
declare v_hint text; v_state text; v_msg text;
begin
  begin
    execute p_sql;
  exception when others then
    get stacked diagnostics v_hint = pg_exception_hint, v_state = returned_sqlstate, v_msg = message_text;
    if p_expect is null or v_hint = p_expect or v_state = p_expect then
      raise notice 'PASS: % (% %)', label, coalesce(nullif(v_hint, ''), v_state), v_msg;
      return;
    end if;
    raise exception 'FAIL: % — expected %, got hint=% state=% msg=%', label, p_expect, v_hint, v_state, v_msg;
  end;
  raise exception 'FAIL: % — statement succeeded but should have failed', label;
end $$;
grant execute on all functions in schema test to authenticated, anon;

create table test.ids (k text primary key, v uuid);
grant all on test.ids to authenticated;
create function test.id(p text) returns uuid language sql stable as $$ select v from test.ids where k = p $$;
grant execute on function test.id(text) to authenticated;

create function test.stock(p text) returns int language sql stable security definer as $$
  select current_stock from public.products where id = test.id(p) $$;
grant execute on function test.stock(text) to authenticated, anon;

-- ---------------------------------------------------------------- users -----
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000a', 'nasr@example.com', '{"name":"Nasr"}');
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000b', 'mona@example.com', '{"name":"Mona"}'),
  ('00000000-0000-0000-0000-00000000000c', 'ahmed@example.com', '{"name":"Ahmed"}'),
  ('00000000-0000-0000-0000-00000000000d', 'pending@example.com', '{"name":"Pending"}');

select test.ok((select role = 'admin' and active from profiles where email = 'nasr@example.com'), 'first user becomes active admin');
select test.ok((select role = 'employee' and not active from profiles where email = 'ahmed@example.com'), 'later signups are inactive employees');

\set admin    '''00000000-0000-0000-0000-00000000000a'''
\set manager  '''00000000-0000-0000-0000-00000000000b'''
\set employee '''00000000-0000-0000-0000-00000000000c'''
\set pending  '''00000000-0000-0000-0000-00000000000d'''

-- admin approves users
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
update profiles set role = 'manager', active = true where id = :manager;
update profiles set active = true where id = :employee;
select set_user_stores(:manager, true, null), set_user_stores(:employee, true, null);  -- pre-store-access behaviour; restrictions are tested in stores.sql
select test.ok((select role from profiles where id = :manager) = 'manager', 'admin can promote to manager');
select test.fails($$update profiles set role = 'employee' where id = '00000000-0000-0000-0000-00000000000a'$$, 'LAST_ADMIN', 'last admin cannot be demoted');
reset role;

-- employee cannot escalate
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$update profiles set role = 'admin' where id = '00000000-0000-0000-0000-00000000000c'$$, 'FORBIDDEN', 'employee cannot make self admin');
update profiles set name = 'Ahmed A.' where id = :employee;
select test.ok((select name from profiles where id = :employee) = 'Ahmed A.', 'user can rename self');
reset role;

-- manager cannot manage admins / managers
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails($$update profiles set active = false where id = '00000000-0000-0000-0000-00000000000a'$$, '42501', 'manager cannot deactivate admin');
select test.fails($$update profiles set role = 'manager' where id = '00000000-0000-0000-0000-00000000000c'$$, 'FORBIDDEN', 'manager cannot promote employee');
reset role;

-- ------------------------------------------------------------ locations -----
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
with w as (insert into locations (name, kind) values ('Main Warehouse', 'warehouse') returning id)
insert into test.ids select 'wh', id from w;
with r as (insert into locations (name, kind, parent_id) values ('Rack A', 'rack', test.id('wh')) returning id)
insert into test.ids select 'rackA', id from r;
with r as (insert into locations (name, kind, parent_id) values ('Rack B', 'rack', test.id('wh')) returning id)
insert into test.ids select 'rackB', id from r;
with s as (insert into locations (name, kind, parent_id) values ('Shelf 03', 'shelf', test.id('rackA')) returning id)
insert into test.ids select 'A03', id from s;
with s as (insert into locations (name, kind, parent_id) values ('Shelf 01', 'shelf', test.id('rackB')) returning id)
insert into test.ids select 'B01', id from s;
select test.ok((select label from location_paths where id = test.id('A03')) = 'Rack A / Shelf 03', 'location label hides warehouse');
select test.ok((select path from location_paths where id = test.id('A03')) = 'Main Warehouse / Rack A / Shelf 03', 'full location path');
select test.fails(format($$update locations set parent_id = %L where id = %L$$, test.id('A03'), test.id('rackA')), 'LOCATION_CYCLE', 'location cycle rejected');
reset role;

-- ------------------------------------------------------------- products -----
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select product_create('{"name":"X"}'::jsonb, 0)$$, 'FORBIDDEN', 'employee cannot create product (default setting)');
select test.fails($$insert into products (name) values ('Sneaky')$$, '42501', 'direct product insert denied');
reset role;

select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
insert into test.ids
select 'cable', (product_create(jsonb_build_object(
  'name', 'Samsung Cable', 'sku', 'CAB-001', 'barcode', '6291041500213', 'barcode_format', 'ean_13',
  'category_id', (select id from categories where name = 'Cables'), 'minimum_stock', 10,
  'location_id', test.id('A03'), 'purchase_price', 2.5), 100) -> 'product' ->> 'id')::uuid;
select test.ok(test.stock('cable') = 100, 'product created with initial stock 100');
select test.ok((select count(*) = 1 and min(type::text) = 'initial' from stock_movements where product_id = test.id('cable')), 'initial movement recorded');

insert into test.ids
select 'upc', (product_create('{"name":"UPC Item","barcode":"036000291452","barcode_format":"upc_a","minimum_stock":0}'::jsonb, 5) -> 'product' ->> 'id')::uuid;

select test.fails($$select product_create('{"name":"Dup","barcode":"6291041500213"}'::jsonb, 0)$$, 'DUPLICATE_BARCODE', 'duplicate EAN-13 rejected');
select test.fails($$select product_create('{"name":"Dup","barcode":"0036000291452","barcode_format":"ean_13"}'::jsonb, 0)$$, 'DUPLICATE_BARCODE', 'UPC-A vs EAN-13 duplicate detected');
select test.fails($$select product_create('{"name":"Dup","sku":"cab-001"}'::jsonb, 0)$$, 'DUPLICATE_SKU', 'duplicate SKU rejected (case-insensitive)');
select test.fails(format($$update products set barcode = '6291041500213' where id = %L$$, test.id('upc')), '23505', 'barcode update to duplicate rejected by unique index');
select test.ok((select normalize_barcode('01234565', 'upc_e')) = '0012345000065', 'UPC-E normalised');
reset role;

-- ---------------------------------------------------------- stock maths -----
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select stock_remove(test.id('cable'), 1, null, null, '11111111-1111-1111-1111-111111111111');
select test.ok(test.stock('cable') = 99, '100 - 1 = 99');
select stock_add(test.id('cable'), 1, null, null, '22222222-2222-2222-2222-000000000000');
select test.ok(test.stock('cable') = 100, '99 + 1 = 100');
select stock_remove(test.id('cable'), 25, null, null, '22222222-2222-2222-2222-222222222222');
select test.ok(test.stock('cable') = 75, '100 - 25 = 75');

-- idempotency: replaying the same request does nothing
select test.ok((stock_remove(test.id('cable'), 25, null, null, '22222222-2222-2222-2222-222222222222') ->> 'duplicate')::boolean, 'replayed request flagged duplicate');
select test.ok(test.stock('cable') = 75, 'replayed request did not change stock');
select test.ok((select count(*) from stock_movements where request_id = '22222222-2222-2222-2222-222222222222') = 1, 'one movement per request id');

select test.fails(format($$select stock_remove(%L, 76)$$, test.id('cable')), 'INSUFFICIENT_STOCK', 'cannot remove more than available');
select test.ok(test.stock('cable') = 75, 'failed removal left stock unchanged');
select test.fails(format($$select stock_remove(%L, 0)$$, test.id('cable')), 'INVALID_QUANTITY', 'zero quantity rejected');
select test.fails(format($$select stock_add(%L, -5)$$, test.id('cable')), 'INVALID_QUANTITY', 'negative add rejected');

-- direct writes are impossible
select test.fails(format($$update products set current_stock = 999 where id = %L$$, test.id('cable')), '42501', 'employee cannot write current_stock');
select test.fails($$insert into stock_movements (product_id, type, quantity, delta, stock_before, stock_after) select id, 'add', 1, 1, 0, 1 from products limit 1$$, '42501', 'direct movement insert denied');
select test.fails($$update stock_levels set quantity = 999$$, '42501', 'direct stock_levels update denied');
select test.fails($$select _change_level(null, null, 1, true)$$, '42501', 'internal functions not callable');

-- employee restrictions
select test.fails(format($$select stock_transfer(%L, %L, %L, 1)$$, test.id('cable'), test.id('A03'), test.id('B01')), 'FORBIDDEN', 'employee cannot transfer');
select test.fails(format($$select stock_adjust(%L, -2, 'Physical count')$$, test.id('cable')), 'FORBIDDEN', 'employee cannot adjust');
select test.fails(format($$select product_delete(%L)$$, test.id('cable')), 'FORBIDDEN', 'employee cannot delete products');
update products set minimum_stock = 0 where id = test.id('cable');
select test.ok((select minimum_stock from products where id = test.id('cable')) = 10, 'employee product update silently blocked by RLS');
select test.ok((select count(*) from audit_log) = 0, 'employee cannot see audit log');
update settings set allow_negative_stock = true;
reset role;
select test.ok((select not allow_negative_stock from settings), 'employee cannot change settings');

-- ------------------------------------------------------------- transfer -----
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select stock_transfer(test.id('cable'), test.id('A03'), test.id('B01'), 5, 'move to B');
select test.ok(test.stock('cable') = 75, 'transfer keeps total');
select test.ok((select quantity from stock_levels where product_id = test.id('cable') and location_id = test.id('A03')) = 70, 'source decreased');
select test.ok((select quantity from stock_levels where product_id = test.id('cable') and location_id = test.id('B01')) = 5, 'destination increased');
select test.fails(format($$select stock_transfer(%L, %L, %L, 6)$$, test.id('cable'), test.id('B01'), test.id('A03')), 'INSUFFICIENT_STOCK', 'cannot transfer more than location holds');
select test.fails(format($$select stock_transfer(%L, %L, %L, 1)$$, test.id('cable'), test.id('B01'), test.id('B01')), 'SAME_LOCATION', 'same-location transfer rejected');
select test.fails(format($$select stock_adjust(%L, -2, 'Physical count')$$, test.id('cable')), 'FORBIDDEN', 'manager cannot adjust');
select test.fails(format($$select product_delete(%L)$$, test.id('cable')), 'FORBIDDEN', 'manager cannot delete products');
reset role;

-- split stock removal
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails(format($$select stock_remove(%L, 72)$$, test.id('cable')), 'SPLIT_STOCK', 'split stock needs explicit location');
select stock_remove(test.id('cable'), 3, test.id('B01'));
select test.ok((select quantity from stock_levels where product_id = test.id('cable') and location_id = test.id('B01')) = 2, 'remove from explicit location');
select test.ok(test.stock('cable') = 72, 'total after location remove = 72');
reset role;

-- ---------------------------------------------------- adjust (admin only) ---
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select test.fails(format($$select stock_adjust(%L, -2, '  ')$$, test.id('cable')), 'REASON_REQUIRED', 'adjustment needs reason');
select stock_adjust(test.id('cable'), -2, 'Physical count');
select test.ok(test.stock('cable') = 70, 'admin adjustment -2 applied');
select test.ok((select reason = 'Physical count' and stock_before = 72 and stock_after = 70 from stock_movements where type = 'adjust'), 'adjustment recorded with before/after + reason');
reset role;

-- ------------------------------------------------- low / out of stock -------
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select stock_adjust(test.id('cable'), -59, 'Count', test.id('A03'));   -- 70 -> 11 (A03 holds 68 -> 9, B01 holds 2)
select test.ok(test.stock('cable') = 11 and (select status from product_overview where id = test.id('cable')) = 'in_stock', 'stock 11 / min 10 -> IN STOCK');
select stock_transfer(test.id('cable'), test.id('B01'), test.id('A03'), 2);
select stock_remove(test.id('cable'), 2);
select test.ok(test.stock('cable') = 9 and (select status from product_overview where id = test.id('cable')) = 'low_stock', 'stock 9 / min 10 -> LOW STOCK');
select test.ok((select count(*) from notifications where product_id = test.id('cable') and kind = 'low_stock') = 1, 'low stock notification created');
select stock_remove(test.id('cable'), 9);
select test.ok(test.stock('cable') = 0 and (select status from product_overview where id = test.id('cable')) = 'out_of_stock', 'stock 0 -> OUT OF STOCK');
select test.ok((select count(*) from notifications where product_id = test.id('cable') and kind = 'out_of_stock') = 1, 'out of stock notification created');
select test.ok((select (dashboard_summary() ->> 'out_of_stock')::int) = 1, 'dashboard counts out-of-stock');
select test.fails(format($$select stock_remove(%L, 1)$$, test.id('cable')), 'INSUFFICIENT_STOCK', 'stock never goes below zero');
reset role;

-- -------------------------------------------------------------- undo --------
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
create temp table last_mv as select (stock_remove(test.id('upc'), 1) ->> 'id')::bigint as id;
select test.ok(test.stock('upc') = 4, 'upc 5 -> 4');
select stock_undo((select id from last_mv));
select test.ok(test.stock('upc') = 5, 'undo restores stock');
select test.fails(format($$select stock_undo(%s)$$, (select id from last_mv)), 'ALREADY_UNDONE', 'cannot undo twice');
reset role;

-- ------------------------------------------------------------ restock -------
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
insert into suppliers (name, phone) values ('Gulf Supplies', '+000');
with o as (insert into restock_orders (supplier_id, expected_date) select id, current_date + 3 from suppliers limit 1 returning id)
insert into test.ids select 'po', id from o;
insert into restock_items (restock_order_id, product_id, quantity, cost) values (test.id('po'), test.id('cable'), 50, 2.75);
select test.fails(format($$update restock_orders set status = 'received' where id = %L$$, test.id('po')), '42501', 'status column not directly writable');
select restock_set_status(test.id('po'), 'ordered');
select test.ok((select status from restock_orders where id = test.id('po')) = 'ordered', 'order marked ordered');
select restock_receive(test.id('po'), null, null, '33333333-3333-3333-3333-333333333333');
select test.ok(test.stock('cable') = 50, 'receiving adds 50');
select test.ok((select status from restock_orders where id = test.id('po')) = 'received', 'order received');
select test.ok((select purchase_price from products where id = test.id('cable')) = 2.75, 'purchase price updated from order cost');
select test.fails(format($$select restock_receive(%L, null, null, '33333333-3333-3333-3333-333333333333')$$, test.id('po')), 'ORDER_CLOSED', 'cannot receive twice');
select test.fails(format($$insert into restock_items (restock_order_id, product_id, quantity) values (%L, %L, 1)$$, test.id('po'), test.id('upc')), 'ORDER_CLOSED', 'closed order items locked');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select count(*) from restock_orders) = 0, 'employees cannot see purchasing');
reset role;

-- ------------------------------------------------------------ audit ---------
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.ok((select count(*) from audit_log where summary like 'Ahmed A. removed 25 units from Samsung Cable%' and (before ->> 'stock')::int = 100 and (after ->> 'stock')::int = 75) = 1, 'audit: "Ahmed removed 25 units", before 100 after 75');
select test.ok((select count(*) from audit_log where action = 'stock.adjust' and summary like '%reason: Physical count%') = 1, 'audit records adjustment reason');
select test.ok((select count(*) from audit_log where entity = 'profiles' and action = 'update') >= 2, 'role changes audited');
select test.ok((select count(*) from stock_movements) = (select count(*) from audit_log where action like 'stock.%'), 'every movement has an audit record');
select test.fails($$delete from audit_log$$, '42501', 'audit log cannot be deleted');
reset role;
select test.fails($$update stock_movements set quantity = 1$$, 'IMMUTABLE', 'movements immutable even for owner');

-- ------------------------------------------------- delete / archive ---------
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select test.ok(product_delete(test.id('cable')) = 'archived', 'product with history is archived, not deleted');
insert into test.ids select 'fresh', (product_create('{"name":"Fresh"}'::jsonb, 0) -> 'product' ->> 'id')::uuid;
select test.ok(product_delete(test.id('fresh')) = 'deleted', 'product without history is deleted');
insert into test.ids select 'nobc', (product_create('{"name":"Bolt M6"}'::jsonb, 0) -> 'product' ->> 'id')::uuid;
select test.ok(product_assign_internal_barcode(test.id('nobc')) like 'INV%', 'internal Code128 barcode generated');
select test.fails(format($$select product_assign_internal_barcode(%L)$$, test.id('upc')), 'HAS_BARCODE', 'never overwrite manufacturer barcode');
reset role;

-- ------------------------------------------------------------ search --------
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select count(*) from search_products('291452')) = 1, 'search by partial barcode');
select test.ok((select count(*) from search_products('0036000291452')) = 1, 'search by EAN-13 form of UPC-A');
select test.ok((select count(*) from search_products('bolt')) = 1, 'search by name');
select test.ok((select count(*) from search_products('cab-001', null, null, null, true)) = 1, 'search by SKU incl. archived');
select test.ok((select count(*) from search_products('Rack A', null, null, null, true)) >= 1, 'search by location');
select test.ok((select count(*) from search_products(null, null, null, test.id('rackA'), true)) >= 1, 'filter by parent location includes children');
reset role;

-- ---------------------------------------------------- inactive / anon --------
select set_config('request.jwt.claim.sub', :pending, false); set role authenticated;
select test.ok((select count(*) from products) = 0, 'unapproved user sees no products');
select test.fails(format($$select stock_add(%L, 1)$$, test.id('upc')), 'FORBIDDEN', 'unapproved user cannot change stock');
select test.ok((select count(*) from profiles) = 1, 'unapproved user sees only own profile');
reset role;
set role anon;
select test.fails($$select * from products$$, '42501', 'anon cannot read products');
select test.fails($$select stock_add(gen_random_uuid(), 1)$$, '42501', 'anon cannot call stock functions');
reset role;

-- ------------------------------------------------------------ invariant -----
select test.ok(not exists (
  select 1 from products p
  where p.current_stock <> coalesce((select sum(quantity) from stock_levels sl where sl.product_id = p.id), 0)
), 'invariant: current_stock = sum(stock_levels) for every product');
select test.ok(not exists (select 1 from stock_levels where quantity < 0), 'invariant: no negative location stock');
select test.ok(not exists (
  select 1 from products p where p.current_stock <> coalesce((select sum(delta) from stock_movements m where m.product_id = p.id), 0)
), 'invariant: current_stock = sum(movement deltas)');

\echo 'ALL SQL TESTS PASSED'
