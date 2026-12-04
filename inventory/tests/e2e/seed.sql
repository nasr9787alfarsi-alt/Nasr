-- E2E seed: real users/roles + one product with a real EAN-13 barcode.
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000a', 'nasr@example.com', '{"name":"Nasr"}');
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000c', 'ahmed@example.com', '{"name":"Ahmed"}');
update profiles set active = true where email = 'ahmed@example.com';
update profiles set all_stores = true where email = 'ahmed@example.com';

select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);
set role authenticated;
with w as (insert into locations (name, kind) values ('Main Warehouse', 'warehouse') returning id),
     r as (insert into locations (name, kind, parent_id) select 'Rack A', 'rack', id from w returning id)
insert into locations (name, kind, parent_id) select 'Shelf 03', 'shelf', id from r;
select product_create(jsonb_build_object(
  'name', 'Samsung Cable', 'sku', 'CAB-001', 'barcode', '6291041500213', 'barcode_format', 'ean_13',
  'category_id', (select id from categories where name = 'Cables'), 'minimum_stock', 5,
  'location_id', (select id from locations where name = 'Shelf 03'), 'purchase_price', 2.5), 24);
reset role;
