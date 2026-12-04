-- SQL tests for: critical status, part numbers, permissions matrix, stock-taking,
-- restock recommendations, dashboard stats, expiry alerts and the Excel inbox.
-- Runs after tests.sql in the same database (reuses its users and locations).
\set ON_ERROR_STOP 1
set client_min_messages = notice;
\o /dev/null

\set admin    '''00000000-0000-0000-0000-00000000000a'''
\set manager  '''00000000-0000-0000-0000-00000000000b'''
\set employee '''00000000-0000-0000-0000-00000000000c'''
\set pending  '''00000000-0000-0000-0000-00000000000d'''
grant usage on schema test to service_role;
grant execute on all functions in schema test to service_role;
grant select on test.ids to service_role;

-- ------------------------------------------------------------- status ------
select test.ok(stock_status(0, 10, 3) = 'out_of_stock', 'status: 0 -> out');
select test.ok(stock_status(3, 10, 3) = 'critical_stock', 'status: at critical -> critical');
select test.ok(stock_status(4, 10, 3) = 'low_stock', 'status: above critical, at/below min -> low');
select test.ok(stock_status(11, 10, 3) = 'in_stock', 'status: above min -> healthy');
select test.ok(stock_status(2, 0, 0) = 'in_stock', 'status: no thresholds -> healthy');
select test.ok(stock_status(5, 10) = 'low_stock', 'legacy 2-arg status still works');

-- ------------------------------------------------- part numbers & lookup ---
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
update products set active = true where id = test.id('cable');  -- archived by tests.sql
insert into test.ids
select 'relay', (product_create('{"name":"Relay 24V","part_number":"RL-24-A","minimum_stock":10,"critical_stock":3,"unit":"pcs"}'::jsonb, 12) -> 'product' ->> 'id')::uuid;
select test.fails($$select product_create('{"name":"Other","part_number":"rl-24-a"}'::jsonb, 0)$$, 'DUPLICATE_PART_NUMBER', 'duplicate part number rejected (case-insensitive)');
select test.ok((find_product_by_code('rl-24-a')).id = test.id('relay'), 'lookup by part number');
select test.ok((find_product_by_code('6291041500213')).id = test.id('cable'), 'lookup by EAN-13');
select test.ok((find_product_by_code('CAB-001')).id = test.id('cable'), 'lookup by SKU');
select test.ok((find_product_by_code('36000291452')).id = test.id('upc'), 'lookup by UPC with leading zero lost in a spreadsheet');
select test.ok((find_product_by_code('nope')).id is null, 'unknown code -> null');
select test.ok((select count(*) from search_products('RL-24')) = 1, 'search finds part number');
select test.ok((select status from product_overview where id = test.id('relay')) = 'in_stock', 'overview status healthy at 12');
reset role;

-- ------------------------------------------------- critical notifications --
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select stock_remove(test.id('relay'), 2);   -- 10: low
select test.ok((select status from product_overview where id = test.id('relay')) = 'low_stock', '10 -> low');
select test.ok(exists (select 1 from notifications where product_id = test.id('relay') and kind = 'low_stock'), 'low notification');
select stock_remove(test.id('relay'), 7);   -- 3: critical
select test.ok((select status from product_overview where id = test.id('relay')) = 'critical_stock', '3 -> critical');
select test.ok(exists (select 1 from notifications where product_id = test.id('relay') and kind = 'critical_stock'), 'critical notification');
select stock_add(test.id('relay'), 1);      -- 4: low again (improvement -> no notification)
select test.ok((select count(*) from notifications where product_id = test.id('relay')) = 2, 'no notification when status improves');
select test.ok((select source from stock_movements where product_id = test.id('relay') order by id desc limit 1) = 'app', 'app movements have source=app');
reset role;

-- ------------------------------------------------------- permissions -------
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok('stock.add' = any (my_permissions()) and not ('stock.transfer' = any (my_permissions())), 'employee default permissions');
select test.fails(format($$select stock_transfer(%L, %L, %L, 1)$$, test.id('relay'), null, test.id('B01')), 'FORBIDDEN', 'employee cannot transfer by default');
select test.fails($$select set_role_permissions('[{"role":"employee","permission":"stock.transfer","allowed":true}]')$$, 'FORBIDDEN', 'employee cannot change permissions');
reset role;
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails($$select set_role_permissions('[{"role":"employee","permission":"stock.transfer","allowed":true}]')$$, 'FORBIDDEN', 'manager cannot change permissions');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select set_role_permissions('[{"role":"employee","permission":"stock.transfer","allowed":true},{"role":"employee","permission":"products.create","allowed":true}]');
select test.fails($$select set_role_permissions('[{"role":"admin","permission":"stock.add","allowed":false}]')$$, 'INVALID_ROLE', 'admin permissions are not configurable');
select test.ok((select employees_can_create_products from settings), 'matrix -> legacy settings flag synced');
update settings set employees_can_create_products = false;
select test.ok(not (select allowed from role_permissions where role = 'employee' and permission = 'products.create'), 'legacy settings flag -> matrix synced');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select stock_transfer(test.id('relay'), (select location_id from products where id = test.id('relay')), test.id('B01'), 1);
select test.ok((select quantity from stock_levels where product_id = test.id('relay') and location_id = test.id('B01')) = 1, 'employee transfers after permission granted');
select test.fails($$select product_create('{"name":"Nope"}'::jsonb, 0)$$, 'FORBIDDEN', 'employee products.create revoked again');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select set_role_permissions('[{"role":"employee","permission":"stock.transfer","allowed":false}]');
select test.ok(exists (select 1 from audit_log where entity = 'role_permissions'), 'permission changes are audited');
reset role;
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails(format($$select stock_adjust(%L, 1, 'x')$$, test.id('relay')), 'FORBIDDEN', 'manager cannot adjust by default');
reset role;

-- ------------------------------------------------------- stock-taking ------
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
insert into test.ids select 'count', stock_count_create(test.id('rackA'), null, 'Monthly count');
select test.ok((select count(*) from stock_count_lines where count_id = test.id('count')) >= 1, 'count lines created for Rack A subtree');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails(format($$select stock_count_create(%L)$$, test.id('rackA')), 'FORBIDDEN', 'employee cannot start a stock-take');
select test.ok((select expected from stock_count_lines_view(test.id('count')) limit 1) is null, 'blind count hides expected qty from counters');
select stock_count_scan(test.id('count'), '6291041500213', 1, null, '33333333-3333-3333-3333-000000000001');
select stock_count_scan(test.id('count'), '6291041500213', 1, null, '33333333-3333-3333-3333-000000000001');  -- replay
select stock_count_scan(test.id('count'), '6291041500213', 4, null, '33333333-3333-3333-3333-000000000002');
select test.ok((select counted from stock_count_lines_view(test.id('count')) where product_id = test.id('cable')) = 5, 'scan counting is idempotent per request (1 + 4 = 5)');
select test.fails(format($$select stock_count_apply(%L)$$, test.id('count')), 'FORBIDDEN', 'employee cannot apply a stock-take');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select test.ok((stock_count_apply(test.id('count')) ->> 'adjusted_lines')::int >= 1, 'stock-take applied');
select test.ok((select quantity from stock_levels where product_id = test.id('cable') and location_id = test.id('A03')) = 5, 'counted location set to counted qty');
select test.ok((select source from stock_movements where product_id = test.id('cable') order by id desc limit 1) = 'stock_count', 'count adjustments have source=stock_count');
select test.ok((select reason from stock_movements where product_id = test.id('cable') order by id desc limit 1) like 'Stock count SC-%', 'count adjustment reason names the stock-take');
select test.fails(format($$select stock_count_apply(%L)$$, test.id('count')), 'COUNT_CLOSED', 'stock-take cannot be applied twice');
reset role;

-- ------------------------------------------- restock & dashboard & expiry --
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.ok(exists (select 1 from restock_recommendations() where product_id = test.id('relay')), 'low product recommended for restock');
select test.ok((select recommended from restock_recommendations() where product_id = test.id('relay')) > 0, 'positive recommended quantity');
select restock_create_drafts(jsonb_build_array(jsonb_build_object('product_id', test.id('relay'), 'quantity', 20)));
select test.ok(exists (select 1 from restock_items i join restock_orders o on o.id = i.restock_order_id where i.product_id = test.id('relay') and o.status = 'draft' and i.quantity = 20), 'draft order created from recommendation');
select test.ok(coalesce((select on_order from restock_recommendations() r where r.product_id = test.id('relay')), 20) = 20, 'draft order counted as on-order');
select test.ok((dashboard_stats() ->> 'products')::int >= 3 and (dashboard_stats() -> 'series') is not null, 'dashboard_stats returns totals and series');
select test.ok(jsonb_array_length(dashboard_stats(null, null, 7) -> 'series') = 7, 'series has one point per day');
select test.ok((dashboard_stats(test.id('rackB')) ->> 'total_quantity')::int = 1, 'dashboard filtered by location');
update products set expiry_date = current_date + 5 where id = test.id('relay');
select test.ok(expiry_scan() = 1, 'expiry scan notifies');
select test.ok(expiry_scan() = 0, 'expiry scan notifies once per date');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select restock_recommendations()$$, 'FORBIDDEN', 'employee cannot see recommendations by default');
reset role;

-- ================================================================ Excel ====
-- P2 default: Excel input is OFF and nobody has excel.submit.
select test.ok(not (select inbox_enabled from excel_connection), 'Excel input is off by default');
select test.ok(not exists (select 1 from role_permissions where permission = 'excel.submit' and allowed), 'excel.submit revoked from employees and managers');
select set_config('request.jwt.claim.sub', '', false);
set role service_role;
select excel_register('44444444-0000-0000-0000-0000000000f0', 'stock',
  '{"code":"RL-24-A","type":"ADD","quantity":10,"submitted_by":"ahmed@example.com"}', 'fp-off');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-0000000000f0')).message like 'Excel input is turned off%', 'Excel row rejected while input is off');
select test.ok(not exists (select 1 from stock_movements where request_id = '44444444-0000-0000-0000-0000000000f0'), 'rejected Excel row created no movement');
select test.fails($$select _excel_apply_stock_impl('44444444-0000-0000-0000-0000000000f0')$$, '42501', 'internal Excel apply not callable');
reset role;
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.fails($$select excel_set_inbox(true)$$, 'FORBIDDEN', 'manager cannot turn Excel input on');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select excel_set_inbox(true);
reset role;
select test.ok((select inbox_enabled from excel_connection), 'admin turned Excel input on (audited)');
select test.ok(exists (select 1 from audit_log where entity = 'excel_connection' and summary like '%Excel input ON%'), 'input switch is audited');
-- Legacy input tests below: an admin has enabled input and granted excel.submit.
update role_permissions set allowed = true where role in ('employee', 'manager') and permission = 'excel.submit';
select set_config('request.jwt.claim.sub', '', false);
set role service_role;
-- ADD from Excel, signed by the employee's email.
select excel_register('44444444-0000-0000-0000-000000000001', 'stock',
  '{"code":"RL-24-A","type":"ADD","quantity":10,"location":"","reference":"PO-77","notes":"from excel","submitted_by":"AHMED@example.com"}', 'fp1');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000001')).status = 'applied', 'excel ADD applied');
select test.ok((select count(*) from stock_movements where request_id = '44444444-0000-0000-0000-000000000001') = 1, 'excel ADD created one movement');
select test.ok((select source = 'excel' and reference = 'PO-77' and user_name = 'Ahmed A.' from stock_movements where request_id = '44444444-0000-0000-0000-000000000001'), 'movement attributed to submitter with source/reference');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000001')).status = 'applied', 're-applying is a no-op');
select excel_register('44444444-0000-0000-0000-000000000001', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":999}', 'other');
select excel_apply_stock('44444444-0000-0000-0000-000000000001');
select test.ok((select count(*) from stock_movements where request_id = '44444444-0000-0000-0000-000000000001') = 1, 'same Transaction ID never applied twice');
select test.ok(test.stock('relay') = 14, 'stock 4 + 10 = 14');

-- REMOVE too much: rejected, stock unchanged — even when negative stock is allowed in settings.
update settings set allow_negative_stock = true;
select excel_register('44444444-0000-0000-0000-000000000002', 'stock', '{"code":"RL-24-A","type":"REMOVE","quantity":50,"submitted_by":"ahmed@example.com"}', 'fp2');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000002')).status = 'rejected', 'excel REMOVE beyond stock rejected');
select test.ok((select message from excel_transactions where id = '44444444-0000-0000-0000-000000000002') like 'Not enough stock%', 'rejection explains why');
select test.ok(test.stock('relay') = 14, 'rejected REMOVE left stock unchanged');
update settings set allow_negative_stock = false;

-- Validation
select excel_register('44444444-0000-0000-0000-000000000003', 'stock', '{"code":"RL-24-A","type":"REMOVE","quantity":"2.5","submitted_by":"ahmed@example.com"}', 'fp3');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000003')).message like 'Quantity must be a whole number%', 'decimal quantity rejected');
select excel_register('44444444-0000-0000-0000-000000000004', 'stock', '{"code":"RL-24-A","type":"TAKE","quantity":1,"submitted_by":"ahmed@example.com"}', 'fp4');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000004')).message like 'Type must be ADD or REMOVE%', 'invalid type rejected');
select excel_register('44444444-0000-0000-0000-000000000005', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":1,"submitted_by":"intruder@evil.test"}', 'fp5');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000005')).message like '%is not a user of the inventory app%', 'unknown submitter rejected');
select excel_register('44444444-0000-0000-0000-000000000006', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":1,"submitted_by":"pending@example.com"}', 'fp6');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000006')).message like '%not active%', 'inactive submitter rejected');
select excel_register('44444444-0000-0000-0000-000000000007', 'stock', '{"code":"NEW-PART-9","type":"ADD","quantity":1,"submitted_by":"ahmed@example.com"}', 'fp7');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000007')).message like 'No product with barcode/part number%', 'unknown product rejected');
select excel_register('44444444-0000-0000-0000-000000000008', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":1,"location":"Nowhere","submitted_by":"ahmed@example.com"}', 'fp8');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000008')).message like 'Location "Nowhere" not found%', 'unknown location rejected');
select excel_register('44444444-0000-0000-0000-000000000009', 'stock', '{"code":"6291041500213","type":"سحب","quantity":"1","location":"Rack A / Shelf 03","submitted_by":"ahmed@example.com"}', 'fp9');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000009')).status = 'applied', 'Arabic type + location label accepted');
select test.ok((select from_location_id from stock_movements where request_id = '44444444-0000-0000-0000-000000000009') = test.id('A03'), 'location resolved');
select test.ok((select count(*) from stock_movements where source = 'excel') = 2, 'rejections created no movements');

-- Duplicate reference (same row typed twice without an ID)
select excel_register('44444444-0000-0000-0000-000000000010', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":10,"reference":"po-77","submitted_by":"ahmed@example.com"}', 'fp10');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000010')).message like 'Duplicate: reference%', 'duplicate reference rejected');

-- Permission: excel.submit revoked -> rejected.
update role_permissions set allowed = false where role = 'employee' and permission = 'excel.submit';
select excel_register('44444444-0000-0000-0000-000000000011', 'stock', '{"code":"RL-24-A","type":"ADD","quantity":1,"submitted_by":"ahmed@example.com"}', 'fp11');
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000011')).message like '%not allowed to submit%', 'submitter without excel.submit rejected');
update role_permissions set allowed = true where role = 'employee' and permission = 'excel.submit';

-- New product row
select excel_register('44444444-0000-0000-0000-000000000020', 'product',
  '{"name":"Fuse 10A","barcode":"4006381333931","part_number":"FU-10","category":"electrical","location":"Main Warehouse / Rack B / Shelf 01","initial_quantity":30,"minimum_stock":10,"critical_stock":4,"unit":"pcs","submitted_by":"mona@example.com"}', 'np1');
select test.ok((excel_apply_product('44444444-0000-0000-0000-000000000020')).status = 'applied', 'new product from Excel created');
select test.ok((select current_stock = 30 and critical_stock = 4 and barcode_format = 'ean_13' from products where part_number = 'FU-10'), 'new product has initial stock and thresholds');
select excel_apply_product('44444444-0000-0000-0000-000000000020');
select test.ok((select count(*) from products where part_number = 'FU-10') = 1, 'new product row never applied twice');
select excel_register('44444444-0000-0000-0000-000000000021', 'product', '{"name":"Fuse dup","barcode":"4006381333931","submitted_by":"mona@example.com"}', 'np2');
select test.ok((excel_apply_product('44444444-0000-0000-0000-000000000021')).message like 'This barcode already belongs to%', 'duplicate barcode new product rejected');
select excel_register('44444444-0000-0000-0000-000000000022', 'product', '{"name":"Thing","category":"Nope","submitted_by":"mona@example.com"}', 'np3');
select test.ok((excel_apply_product('44444444-0000-0000-0000-000000000022')).message like 'Category "Nope" does not exist%', 'unknown category rejected');
select excel_register('44444444-0000-0000-0000-000000000023', 'product', '{"name":"Thing","submitted_by":"ahmed@example.com"}', 'np4');
select test.ok((excel_apply_product('44444444-0000-0000-0000-000000000023')).message like 'Permission denied%', 'employee cannot create products via Excel by default');

-- Retry a rejected row after fixing the cause
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select product_create('{"name":"New Part 9","part_number":"NEW-PART-9"}'::jsonb, 0);
select excel_retry('44444444-0000-0000-0000-000000000007');
reset role;
select set_config('request.jwt.claim.sub', '', false); set role service_role;
select test.ok((excel_apply_stock('44444444-0000-0000-0000-000000000007')).status = 'applied', 'retried row applied after product was created');

-- Thresholds edited in Excel
select test.ok(excel_apply_thresholds(test.id('relay'), 12, 4, (select version from excel_product_state where product_id = test.id('relay'))) = 'applied', 'threshold edit applied');
select test.ok((select minimum_stock = 12 and critical_stock = 4 from products where id = test.id('relay')), 'thresholds stored');
select test.ok(exists (select 1 from audit_log where actor_name = 'Excel workbook' and entity = 'products'), 'threshold edit audited as Excel workbook');
update excel_product_state set pushed = '{"Minimum Stock Level":12,"Critical Stock Level":4}', pushed_version = version where product_id = test.id('relay');
update products set minimum_stock = 20 where id = test.id('relay');  -- app changes it meanwhile
select test.ok(excel_apply_thresholds(test.id('relay'), 15, 4, (select pushed_version from excel_product_state where product_id = test.id('relay'))) = 'conflict', 'conflicting threshold edit -> app wins');
select test.ok(excel_apply_thresholds(test.id('relay'), 5, 9, 0) like 'invalid:%', 'critical above minimum rejected');

-- Version bumps & lease
select test.ok((select version > pushed_version from excel_product_state where product_id = test.id('relay')), 'app change bumps excel version');
select test.ok(excel_lease_acquire('worker-1', 60), 'lease acquired');
select test.ok(not excel_lease_acquire('worker-2', 60), 'second worker cannot take the lease');
select excel_lease_release('worker-1');
select test.ok(excel_lease_acquire('worker-2', 60), 'lease free after release');
select excel_lease_release('worker-2');
reset role;

-- Clients cannot touch the sync internals
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select test.fails($$select excel_apply_stock('44444444-0000-0000-0000-000000000001')$$, '42501', 'clients cannot call excel_apply_stock');
select test.fails($$select * from excel_connection$$, '42501', 'clients cannot read the connection (token)');
select test.ok((excel_status() ->> 'applied_24h')::int >= 4, 'admin sees excel status');
reset role;
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$select excel_status()$$, 'FORBIDDEN', 'employee cannot see excel status');
select test.ok((select count(*) from excel_transactions) = 0, 'employee cannot read excel inbox');
reset role;

-- --------------------------------------------------------------- invariant --
select test.ok(not exists (
  select 1 from products p
  where p.current_stock <> coalesce((select sum(quantity) from stock_levels sl where sl.product_id = p.id), 0)
), 'invariant: current_stock = sum(stock_levels)');
select test.ok(not exists (
  select 1 from products p where p.current_stock <> coalesce((select sum(delta) from stock_movements m where m.product_id = p.id), 0)
), 'invariant: current_stock = sum(movement deltas)');
select test.ok(not exists (select 1 from stock_levels where quantity < 0), 'invariant: no negative stock');

\echo 'ALL ADVANCED SQL TESTS PASSED'
