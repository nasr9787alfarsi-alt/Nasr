-- SQL tests: private product images, reference photos, visual-search matching,
-- photo identification requests. Runs after tests.sql, advanced.sql, stores.sql.
\set ON_ERROR_STOP 1
set client_min_messages = notice;
\o /dev/null

\set admin    '''00000000-0000-0000-0000-00000000000a'''
\set manager  '''00000000-0000-0000-0000-00000000000b'''
\set employee '''00000000-0000-0000-0000-00000000000c'''
\set pending  '''00000000-0000-0000-0000-00000000000d'''

-- unit vectors along axis k (plus a small tilt toward axis j) for predictable similarity
create function test.vec(k int, j int default null, w real default 0) returns extensions.vector language sql immutable as $$
  select (array_agg(case when i = k then 1.0 when i = j then w else 0 end order by i))::real[]::extensions.vector
    from generate_series(1, 384) i $$;
grant execute on function test.vec(int, int, real) to authenticated, service_role;

-- ---------------------------------------------------------------- storage --
select test.ok((select not public from storage.buckets where id = 'product-images'), 'product-images bucket is private');
select test.ok((select allowed_mime_types = array['image/jpeg'] from storage.buckets where id = 'product-images'), 'bucket only accepts JPEG (server re-encodes)');
select test.ok(not exists (select 1 from pg_policies where schemaname = 'storage' and tablename = 'objects'
                            and (qual like '%product-images%' or with_check like '%product-images%')),
  'no storage policy lets a browser read or write product images');
insert into storage.objects (bucket_id, name) values ('product-images', 'products/x/secret.jpg');
set role authenticated; select set_config('request.jwt.claim.sub', :admin, false);
select test.ok((select count(*) from storage.objects where bucket_id = 'product-images') = 0, 'even an admin session cannot list/read bucket objects directly');
select test.fails($$insert into storage.objects (bucket_id, name) values ('product-images', 'products/evil.jpg')$$, null, 'browser upload to bucket refused');
reset role;
set role anon; select set_config('request.jwt.claim.sub', '', false);
select test.ok((select count(*) from storage.objects) = 0, 'anonymous cannot see objects');
reset role;
delete from storage.objects;

-- ----------------------------------------------------- products columns ----
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
insert into test.ids select 'mcb16', (product_create_ext(jsonb_build_object('name', 'MCB 1P 16A C', 'part_number', 'A9F74116',
  'manufacturer', 'Schneider Electric', 'model', 'iC60N', 'location_id', test.id('A03'), 'image_url', 'https://evil.example/track.png'), 4) -> 'product' ->> 'id')::uuid;
select test.ok((select manufacturer = 'Schneider Electric' and model = 'iC60N' from products where id = test.id('mcb16')), 'product_create_ext stores manufacturer/model');
select test.ok((select image_url is null from products where id = test.id('mcb16')), 'image_url from the client is ignored on create');
update products set image_url = 'https://evil.example/x.png', manufacturer = 'Schneider' where id = test.id('mcb16');
select test.ok((select image_url is null and manufacturer = 'Schneider' from products where id = test.id('mcb16')), 'image_url cannot be set by a browser update; other columns still update');
insert into test.ids select 'mcb20', (product_create_ext(jsonb_build_object('name', 'MCB 1P 20A C', 'part_number', 'A9F74120', 'manufacturer', 'Schneider Electric'), 0) -> 'product' ->> 'id')::uuid;
insert into test.ids select 'contactor', (product_create(jsonb_build_object('name', 'Contactor 3P 9A 24VDC', 'part_number', 'LC1D09BD', 'location_id', test.id('A03')), 2) -> 'product' ->> 'id')::uuid;
select test.ok((select manufacturer is null from product_overview where id = test.id('contactor')), 'plain product_create still works');
select test.ok((select manufacturer from product_overview where id = test.id('mcb20')) = 'Schneider Electric', 'product_overview exposes manufacturer');
reset role;

-- ------------------------------------------------------ reference photos --
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.fails($$insert into product_images (product_id, path, thumb_path) values (test.id('mcb16'), 'products/a.jpg', 'products/a_t.jpg')$$, null,
  'browser cannot insert reference photos (server only)');
reset role;

-- the app server (service role) inserts photos
set role service_role;
insert into product_images (id, product_id, path, thumb_path, sort_order, status, embedding, embedding_model) values
  ('10000000-0000-0000-0000-000000000001', test.id('mcb16'), 'products/m16/front.jpg', 'products/m16/front_t.jpg', 0, 'ready', test.vec(1, 2, 0.3), 'm1'),
  ('10000000-0000-0000-0000-000000000002', test.id('mcb16'), 'products/m16/side.jpg',  'products/m16/side_t.jpg',  1, 'ready', test.vec(1, 3, 0.5), 'm1'),
  ('10000000-0000-0000-0000-000000000003', test.id('mcb20'), 'products/m20/front.jpg', 'products/m20/front_t.jpg', 0, 'ready', test.vec(1, 2, 0.9), 'm1'),
  ('10000000-0000-0000-0000-000000000004', test.id('contactor'), 'products/c/front.jpg', 'products/c/front_t.jpg', 0, 'ready', test.vec(50), 'm1'),
  ('10000000-0000-0000-0000-000000000005', test.id('contactor'), 'products/c/old.jpg', 'products/c/old_t.jpg', 5, 'ready', test.vec(1), 'other-model'),
  ('10000000-0000-0000-0000-000000000006', test.id('contactor'), 'products/c/new.jpg', 'products/c/new_t.jpg', 6, 'pending', null, null);
reset role;
select test.fails($$insert into product_images (product_id, path, thumb_path) values (test.id('mcb16'), 'products/../x.jpg', 'products/t.jpg')$$, null, 'path traversal rejected');
select test.fails($$insert into product_images (product_id, path, thumb_path) values (test.id('mcb16'), 'reviews/x.jpg', 'products/t.jpg')$$, null, 'photo path must be under products/');
select test.ok((select image_url from products where id = test.id('mcb16')) = 'products/m16/front_t.jpg', 'cover = first photo thumbnail');
set role service_role;
update product_images set sort_order = -1 where id = '10000000-0000-0000-0000-000000000002';
reset role;
select test.ok((select image_url from products where id = test.id('mcb16')) = 'products/m16/side_t.jpg', 'reordering changes the cover');
set role service_role;
delete from product_images where id = '10000000-0000-0000-0000-000000000002';
reset role;
select test.ok((select image_url from products where id = test.id('mcb16')) = 'products/m16/front_t.jpg', 'deleting the cover promotes the next photo');
set role service_role;
insert into product_images (id, product_id, path, thumb_path, sort_order, status, embedding, embedding_model) values
  ('10000000-0000-0000-0000-000000000002', test.id('mcb16'), 'products/m16/side.jpg', 'products/m16/side_t.jpg', 1, 'ready', test.vec(1, 3, 0.5), 'm1');
reset role;

select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select count(*) from product_images where product_id = test.id('mcb16')) = 2, 'technician can list reference photos');
select test.fails($$select embedding from product_images limit 1$$, '42501', 'embedding vectors are not exposed to browsers');
select test.fails($$update product_images set sort_order = 9$$, '42501', 'technician cannot reorder photos');
select test.fails($$delete from product_images$$, '42501', 'technician cannot delete photos');

-- ------------------------------------------------------------ matching ----
-- query close to the mcb16 front photo
select test.ok((select product_id from vision_match(test.vec(1, 2, 0.35), 'm1') limit 1) = test.id('mcb16'), 'best match first');
select test.ok((select count(*) from vision_match(test.vec(1, 2, 0.35), 'm1')) = 3, 'one row per product (photos grouped)');
select test.ok((select matched_images from vision_match(test.vec(1, 2, 0.35), 'm1') where product_id = test.id('mcb16')) = 2, 'matched photo count');
select test.ok((select similarity > 0.99 from vision_match(test.vec(1, 2, 0.35), 'm1') limit 1), 'similarity is cosine (near 1 for near-identical)');
select test.ok((select array_agg(similarity order by ord) = array_agg(similarity order by similarity desc)
                 from (select similarity, row_number() over () ord from vision_match(test.vec(1, 2, 0.35), 'm1')) x), 'sorted by similarity');
select test.ok(not exists (select 1 from vision_match(test.vec(1), 'm1') where image_id = '10000000-0000-0000-0000-000000000005'),
  'vectors from another model version are never compared');
select test.ok(not exists (select 1 from vision_match(test.vec(1), 'm1') where image_id = '10000000-0000-0000-0000-000000000006'), 'pending photos are not searched');
select test.ok((select part_number = 'A9F74116' and manufacturer = 'Schneider' and current_stock = 4
                  from vision_match(test.vec(1, 2, 0.35), 'm1') where product_id = test.id('mcb16')), 'result carries part number, manufacturer, stock');
select test.ok((select stores -> 0 ->> 'quantity' = '4' and jsonb_array_length(stores) = 1
                  from vision_match(test.vec(1, 2, 0.35), 'm1') where product_id = test.id('mcb16')), 'result carries stock per store');
select test.ok((select count(*) from vision_match(test.vec(1, 2, 0.35), 'm1', 1)) = 1, 'limit respected');
reset role;
select set_config('request.jwt.claim.sub', :pending, false); set role authenticated;
select test.fails($$select * from vision_match(test.vec(1), 'm1')$$, 'FORBIDDEN', 'inactive user cannot search');
select test.ok((select count(*) from product_images) = 0, 'inactive user sees no photos');
reset role;
set role anon; select set_config('request.jwt.claim.sub', '', false);
select test.fails($$select * from vision_match(test.vec(1), 'm1')$$, '42501', 'anonymous cannot search');
select test.fails($$select * from product_images$$, '42501', 'anonymous cannot read photo table');
reset role;

-- ------------------------------------------------- identification requests --
set role service_role;
insert into vision_reviews (id, photo_path, thumb_path, created_by, created_by_name) values
  ('20000000-0000-0000-0000-000000000001', 'reviews/r1.jpg', 'reviews/r1_t.jpg', :employee, 'Ahmed');
reset role;
select test.ok(exists (select 1 from notifications where title = 'Photo sent for identification' and body like 'Ahmed%'), 'managers are notified of a request');
select test.fails($$insert into vision_reviews (photo_path, thumb_path) values ('products/x.jpg', 'reviews/t.jpg')$$, null, 'request photo must be under reviews/');
select set_config('request.jwt.claim.sub', :employee, false); set role authenticated;
select test.ok((select count(*) from vision_reviews) = 1, 'sender sees own request');
select test.fails($$insert into vision_reviews (photo_path, thumb_path) values ('reviews/a.jpg', 'reviews/b.jpg')$$, '42501', 'browser cannot insert requests directly');
select test.fails($$update vision_reviews set status = 'resolved'$$, '42501', 'technician cannot resolve requests');
reset role;
-- a second employee would not see it: simulate with the pending→active admin user list
select set_config('request.jwt.claim.sub', :manager, false); set role authenticated;
select test.ok((select count(*) from vision_reviews) = 1, 'manager (products.edit) sees all requests');
select test.ok((vision_status() ->> 'open_reviews')::int = 1 and (vision_status() ->> 'ready')::int = 5 and (vision_status() ->> 'pending')::int = 1, 'vision_status counts');
reset role;

-- products deleted -> photos removed with them
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
insert into test.ids select 'tmp', (product_create(jsonb_build_object('name', 'Temp photo product'), 0) -> 'product' ->> 'id')::uuid;
reset role;
set role service_role;
insert into product_images (product_id, path, thumb_path) values (test.id('tmp'), 'products/tmp/a.jpg', 'products/tmp/a_t.jpg');
reset role;
select set_config('request.jwt.claim.sub', :admin, false); set role authenticated;
select test.ok(product_delete(test.id('tmp')) = 'deleted', 'product without history deleted');
reset role;
select test.ok(not exists (select 1 from product_images where path = 'products/tmp/a.jpg'), 'its photo rows are removed (files are cleaned by the server)');
select test.ok(exists (select 1 from image_trash where path = 'products/tmp/a.jpg') and exists (select 1 from image_trash where path = 'products/tmp/a_t.jpg'),
  'deleted photo files are queued for removal from storage');

\echo 'ALL VISION TESTS PASSED'
