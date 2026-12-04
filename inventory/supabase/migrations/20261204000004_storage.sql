-- Product images bucket (public read, manager+/allowed employees write).
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('product-images', 'product-images', true, 5242880, array['image/jpeg', 'image/png', 'image/webp'])
on conflict (id) do nothing;

create policy "product images are public" on storage.objects for select
  using (bucket_id = 'product-images');

create policy "staff upload product images" on storage.objects for insert to authenticated
  with check (bucket_id = 'product-images' and (public.has_role('manager') or
    (public.has_role('employee') and (select employees_can_create_products from public.settings where id = 1))));

create policy "staff update product images" on storage.objects for update to authenticated
  using (bucket_id = 'product-images' and public.has_role('manager'));

create policy "admins delete product images" on storage.objects for delete to authenticated
  using (bucket_id = 'product-images' and public.has_role('manager'));
