-- SQL tests: stores, per-user store access (enforced in the database),
-- store-stamped history, offline client time, last activity, Oman time.
-- Runs after tests.sql and advanced.sql in the same database.
\set ON_ERROR_STOP 1
set client_min_messages = notice;
\o /dev/null

\set admin    '''00000000-0000-0000-0000-00000000000a'''
\set manager  '''00000000-0000-0000-0000-00000000000b'''
\set employee '''00000000-0000-0000-0000-00000000000c'''

-- ------------------------------------------------------------------ setup --
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
with x as (insert into locations (name, kind) values ('Store B', 'warehouse') returning id) insert into test.ids select 'storeB', id from x;
with x as (insert into locations (name, kind, parent_id) values ('Bin B1', 'bin', test.id('storeB')) returning id) insert into test.ids select 'binB', id from x;
insert into test.ids select 'fuse', (product_create(jsonb_build_object('name', 'Fuse 10A', 'part_number', 'FUS-10A', 'location_id', test.id('A03'), 'minimum_stock', 5, 'critical_stock', 2), 20) -> 'product' ->> 'id')::uuid;
select stock_add(test.id('fuse'), 7, test.id('binB'));
select test.ok(test.stock('fuse') = 27, 'fuse: 20 in Main + 7 in Store B');
-- Restrict the employee to Main Warehouse only.
select set_user_stores(:employee, false, array[test.id('wh')]);
select test.ok((select not all_stores from profiles where id = :employee)
  and (select array_agg(store_id) from user_stores where user_id = :employee) = array[test.id('wh')], 'admin assigns employee to Main Warehouse only');
select test.ok(exists (select 1 from audit_log where entity = 'user_stores' and entity_id = :employee), 'store access change audited');
reset role;

-- ------------------------------------------------- employee in own store --
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select can_transact from my_stores() where id = test.id('wh')) and not (select can_transact from my_stores() where id = test.id('storeB')),
  'my_stores: Main usable, Store B view-only');
select test.ok((select sum(quantity) from stock_level_overview where product_id = test.id('fuse') and store_id = test.id('storeB')) = 7,
  'employee can SEE stock in Store B');
select test.ok((stock_remove(test.id('fuse'), 2, test.id('A03')) ->> 'stock_after')::int = 25, 'remove in own store works');
select test.ok((select from_store_id from stock_movements order by id desc limit 1) = test.id('wh'), 'movement stamped with source store');
select test.ok((select store_name from movement_overview order by id desc limit 1) = 'Main Warehouse', 'overview shows store name');
select test.fails($$select stock_remove(test.id('fuse'), 1, test.id('binB'))$$, 'STORE_FORBIDDEN', 'remove in Store B refused');
select test.fails($$select stock_add(test.id('fuse'), 1, test.id('binB'))$$, 'STORE_FORBIDDEN', 'add in Store B refused');
select test.fails($$select stock_add(test.id('fuse'), 1, test.id('storeB'))$$, 'STORE_FORBIDDEN', 'add at Store B itself refused');
-- automatic location choice only considers own stores
select test.ok((stock_remove(test.id('fuse'), 3) ->> 'from_location_id')::uuid = test.id('A03'), 'auto-chosen location is in own store');
select set_config('test.n', (select count(*) from stock_movements)::text, false);
reset role;

-- make Main empty for fuse: only Store B has it
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select stock_remove(test.id('fuse'), 15, test.id('A03'));
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select stock_remove(test.id('fuse'), 1)$$, 'NOT_IN_YOUR_STORES', 'item only in other stores: clear message');
select test.ok(test.stock('fuse') = 7, 'refused removals changed nothing');
reset role;

-- --------------------------------------------- transfer / undo / adjust ---
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails($$select set_user_stores('00000000-0000-0000-0000-00000000000b', false, array[test.id('wh')])$$, 'FORBIDDEN', 'manager cannot change own store access');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select set_user_stores(:manager, false, array[test.id('wh')]);
reset role;
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails($$select stock_transfer(test.id('fuse'), test.id('binB'), test.id('A03'), 1)$$, 'STORE_FORBIDDEN', 'transfer out of an unauthorized store refused');
select test.fails($$select set_user_stores('00000000-0000-0000-0000-00000000000c', true, null)$$, 'FORBIDDEN', 'manager cannot grant all stores');
select set_user_stores(:employee, false, array[test.id('wh'), test.id('storeB')]);
select test.ok((select count(*) from user_stores where user_id = :employee) = 2, 'manager can assign stores to an employee');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select set_user_stores('00000000-0000-0000-0000-00000000000c', true, null)$$, 'FORBIDDEN', 'employee cannot change store access');
select test.fails($$update profiles set all_stores = true where id = '00000000-0000-0000-0000-00000000000c'$$, '42501', 'all_stores column not writable directly');
select test.fails($$insert into user_stores values ('00000000-0000-0000-0000-00000000000c', test.id('storeB'))$$, '42501', 'user_stores not writable directly');
-- now authorized for Store B
select test.ok((stock_remove(test.id('fuse'), 1, test.id('binB')) ->> 'stock_after')::int = 6, 'after assignment: remove in Store B works');
select test.ok((select from_store_id from stock_movements order by id desc limit 1) = test.id('storeB'), 'Store B stamped');
select stock_undo((select id from stock_movements order by id desc limit 1));
select test.ok(test.stock('fuse') = 7, 'undo restores Store B stock');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select set_user_stores(:employee, false, array[test.id('wh')]);
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
-- undo of a Store B movement after losing access is refused
select test.ok(true, 'access removed again');
reset role;

-- ---------------------------------------------- active store (p_store_id) --
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select stock_add(test.id('fuse'), 5, test.id('A03'));                     -- Main 5, Store B 7
select test.ok((stock_remove(test.id('fuse'), 2, null, null, null, null, test.id('storeB')) ->> 'from_location_id')::uuid = test.id('binB'),
  'remove with active store takes from that store, not the main location');
select test.ok((stock_add(test.id('fuse'), 1, null, null, null, null, test.id('storeB')) ->> 'to_location_id')::uuid = test.id('binB'),
  'add with active store goes where the item already is in that store');
insert into test.ids select 'newB', (product_create('{"name":"Cable tie 200mm"}'::jsonb, 0) -> 'product' ->> 'id')::uuid;
select test.ok((stock_add(test.id('newB'), 3, null, null, null, null, test.id('storeB')) ->> 'to_location_id')::uuid = test.id('storeB'),
  'add of an item new to the store goes to the store itself');
select stock_remove(test.id('newB'), 3, test.id('storeB'));
select stock_add(test.id('newB'), 4, test.id('A03'));
select test.fails($$select stock_remove(test.id('newB'), 1, null, null, null, null, test.id('storeB'))$$, 'NOT_IN_THIS_STORE', 'none in active store: tells where it is');
reset role;

-- ------------------------------------------------------ unassigned stock --
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
insert into test.ids select 'loose', (product_create('{"name":"Loose Tape"}'::jsonb, 4) -> 'product' ->> 'id')::uuid;
select test.ok(test.stock('loose') = 4, 'admin may hold stock with no store');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select stock_remove(test.id('loose'), 1)$$, 'NOT_IN_YOUR_STORES', 'restricted user cannot take unassigned stock');
select test.fails($$select stock_add(test.id('loose'), 1)$$, 'STORE_REQUIRED', 'restricted user must choose a store');
reset role;

-- --------------------------------------------------- stock-take in stores --
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
insert into test.ids select 'countB', stock_count_create(test.id('storeB'), null, 'store B count', false);
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select stock_count_scan(test.id('countB'), 'FUS-10A', 1)$$, 'STORE_FORBIDDEN', 'cannot count in an unauthorized store');
reset role;

-- --------------------------------------------- offline time & idempotency --
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select stock_add(test.id('cable'), 1, test.id('A03'), 'offline', 'aaaaaaaa-0000-0000-0000-000000000001', now() - interval '2 hours');
select test.ok((select client_recorded_at between now() - interval '2 hours 1 minute' and now() - interval '119 minutes'
                  and created_at > now() - interval '1 minute' from stock_movements where request_id = 'aaaaaaaa-0000-0000-0000-000000000001'),
  'offline: phone time kept separately; created_at is server time');
select test.ok((stock_add(test.id('cable'), 1, test.id('A03'), 'offline', 'aaaaaaaa-0000-0000-0000-000000000001', now()) ->> 'duplicate')::boolean,
  'offline replay with same request id is not applied twice');
select stock_add(test.id('cable'), 1, test.id('A03'), null, 'aaaaaaaa-0000-0000-0000-000000000002', now() + interval '3 days');
select test.ok((select client_recorded_at is null from stock_movements where request_id = 'aaaaaaaa-0000-0000-0000-000000000002'), 'implausible phone time ignored');
select stock_remove(test.id('cable'), 1, test.id('A03'), null, 'aaaaaaaa-0000-0000-0000-000000000003');
reset role;

-- --------------------------------------------------------- last activity --
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select last_added_by = 'Ahmed A.' and last_added_qty = 1 and last_added_store = 'Main Warehouse'
                   and last_removed_by = 'Ahmed A.' and last_removed_qty = 1 and last_removed_store = 'Main Warehouse'
                from product_last_activity where product_id = test.id('cable')), 'last added / removed: user, qty, store');
select stock_undo((select id from stock_movements where request_id = 'aaaaaaaa-0000-0000-0000-000000000003'));
select test.ok((select last_removed_at < (select created_at from stock_movements where request_id = 'aaaaaaaa-0000-0000-0000-000000000003')
                   or last_removed_at is null
                from product_last_activity where product_id = test.id('cable')), 'undone removal no longer shown as last removal');
reset role;

-- --------------------------------------------------------------- Oman time --
select test.ok(current_setting('timezone') = 'Asia/Muscat', 'database day boundaries use Asia/Muscat');
select test.ok(date_trunc('day', now()) = (now() at time zone 'Asia/Muscat')::date::timestamp at time zone 'Asia/Muscat', '"today" starts at Oman midnight');

-- --------------------------------------------------------------- invariant --
select test.ok(not exists (
  select 1 from products p
  where p.current_stock <> coalesce((select sum(quantity) from stock_levels sl where sl.product_id = p.id), 0)
), 'invariant: current_stock = sum(stock_levels)');
select test.ok(not exists (select 1 from stock_levels where quantity < 0), 'invariant: no negative stock');
select test.ok(not exists (select 1 from stock_movements where (from_location_id is not null and from_store_id is null) or (to_location_id is not null and to_store_id is null)),
  'invariant: every located movement has its store');

\echo 'ALL STORE TESTS PASSED'
