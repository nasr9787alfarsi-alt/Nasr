-- =============================================================================
-- Row Level Security & privileges
--  employee: read everything operational, add/remove stock via RPC
--  manager : + products, locations, suppliers, transfers, restock, reports, audit
--  admin   : + categories, settings, delete, adjustments, all users
-- Inactive (unapproved) accounts can read nothing but their own profile.
-- =============================================================================

-- Start from zero: Supabase grants broad table privileges by default.
revoke all on all tables in schema public from anon, authenticated;
revoke all on all sequences in schema public from anon, authenticated;
revoke execute on all functions in schema public from public, anon, authenticated;

alter table public.profiles            enable row level security;
alter table public.settings            enable row level security;
alter table public.categories          enable row level security;
alter table public.locations           enable row level security;
alter table public.suppliers           enable row level security;
alter table public.products            enable row level security;
alter table public.stock_levels        enable row level security;
alter table public.stock_movements     enable row level security;
alter table public.audit_log           enable row level security;
alter table public.notifications       enable row level security;
alter table public.notification_reads  enable row level security;
alter table public.restock_orders      enable row level security;
alter table public.restock_items       enable row level security;

-- ---- profiles ---------------------------------------------------------------
grant select on public.profiles to authenticated;
grant update (name, role, active) on public.profiles to authenticated;
create policy profiles_select on public.profiles for select to authenticated
  using (id = auth.uid() or public.has_role('employee'));
create policy profiles_update on public.profiles for update to authenticated
  using (id = auth.uid() or public.has_role('manager'))
  with check (id = auth.uid() or public.has_role('manager'));   -- fine-grained rules in profiles_guard()

-- ---- settings ---------------------------------------------------------------
grant select on public.settings to authenticated;
grant update (company_name, currency, allow_negative_stock, employees_can_create_products) on public.settings to authenticated;
create policy settings_select on public.settings for select to authenticated using (public.has_role('employee'));
create policy settings_update on public.settings for update to authenticated
  using (public.has_role('admin')) with check (public.has_role('admin'));

-- ---- categories (admin manages) --------------------------------------------
grant select, insert, update, delete on public.categories to authenticated;
create policy categories_select on public.categories for select to authenticated using (public.has_role('employee'));
create policy categories_insert on public.categories for insert to authenticated with check (public.has_role('admin'));
create policy categories_update on public.categories for update to authenticated using (public.has_role('admin')) with check (public.has_role('admin'));
create policy categories_delete on public.categories for delete to authenticated using (public.has_role('admin'));

-- ---- locations (manager+) ---------------------------------------------------
grant select, insert, update, delete on public.locations to authenticated;
create policy locations_select on public.locations for select to authenticated using (public.has_role('employee'));
create policy locations_insert on public.locations for insert to authenticated with check (public.has_role('manager'));
create policy locations_update on public.locations for update to authenticated using (public.has_role('manager')) with check (public.has_role('manager'));
create policy locations_delete on public.locations for delete to authenticated using (public.has_role('admin'));

-- ---- suppliers (manager+) ---------------------------------------------------
grant select, insert, update, delete on public.suppliers to authenticated;
create policy suppliers_select on public.suppliers for select to authenticated using (public.has_role('employee'));
create policy suppliers_insert on public.suppliers for insert to authenticated with check (public.has_role('manager'));
create policy suppliers_update on public.suppliers for update to authenticated using (public.has_role('manager')) with check (public.has_role('manager'));
create policy suppliers_delete on public.suppliers for delete to authenticated using (public.has_role('admin'));

-- ---- products ---------------------------------------------------------------
-- Created via product_create(); stock columns are NOT updatable by clients.
grant select on public.products to authenticated;
grant update (name, sku, barcode, barcode_format, barcode_source, category_id, image_url, minimum_stock,
              purchase_price, selling_price, supplier_id, unit, notes, active)
  on public.products to authenticated;
create policy products_select on public.products for select to authenticated using (public.has_role('employee'));
create policy products_update on public.products for update to authenticated
  using (public.has_role('manager')) with check (public.has_role('manager'));

-- ---- stock (read only; writes through functions) ----------------------------
grant select on public.stock_levels, public.stock_movements to authenticated;
create policy stock_levels_select on public.stock_levels for select to authenticated using (public.has_role('employee'));
create policy stock_movements_select on public.stock_movements for select to authenticated using (public.has_role('employee'));

-- ---- audit log (manager+) ---------------------------------------------------
grant select on public.audit_log to authenticated;
create policy audit_select on public.audit_log for select to authenticated using (public.has_role('manager'));

-- ---- notifications ----------------------------------------------------------
grant select on public.notifications to authenticated;
grant select, insert, delete on public.notification_reads to authenticated;
create policy notifications_select on public.notifications for select to authenticated using (public.has_role('employee'));
create policy notification_reads_select on public.notification_reads for select to authenticated using (user_id = auth.uid());
create policy notification_reads_insert on public.notification_reads for insert to authenticated with check (user_id = auth.uid() and public.has_role('employee'));
create policy notification_reads_delete on public.notification_reads for delete to authenticated using (user_id = auth.uid());

-- ---- restock (manager+) -----------------------------------------------------
grant usage on sequence public.restock_reference_seq to authenticated;
grant select, insert, delete on public.restock_orders to authenticated;
grant update (supplier_id, expected_date, notes) on public.restock_orders to authenticated;
grant select, insert, delete on public.restock_items to authenticated;
grant update (quantity, cost) on public.restock_items to authenticated;
create policy restock_orders_select on public.restock_orders for select to authenticated using (public.has_role('manager'));
create policy restock_orders_insert on public.restock_orders for insert to authenticated with check (public.has_role('manager') and status = 'draft');
create policy restock_orders_update on public.restock_orders for update to authenticated using (public.has_role('manager')) with check (public.has_role('manager'));
create policy restock_orders_delete on public.restock_orders for delete to authenticated using (public.has_role('manager') and status = 'draft');
create policy restock_items_select on public.restock_items for select to authenticated using (public.has_role('manager'));
create policy restock_items_insert on public.restock_items for insert to authenticated with check (public.has_role('manager'));
create policy restock_items_update on public.restock_items for update to authenticated using (public.has_role('manager')) with check (public.has_role('manager'));
create policy restock_items_delete on public.restock_items for delete to authenticated using (public.has_role('manager'));

-- ---- views ------------------------------------------------------------------
grant select on public.location_paths, public.product_overview, public.movement_overview, public.stock_level_overview to authenticated;

-- ---- functions callable from the app ---------------------------------------
grant execute on function
  public.role_rank(public.app_role),
  public.current_app_role(),
  public.has_role(public.app_role),
  public.current_user_name(),
  public.normalize_barcode(text, text),
  public.stock_status(int, int),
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
  public.search_products(text, text, uuid, uuid, boolean, int, int),
  public.dashboard_summary(),
  public.report_top_removed(timestamptz, int),
  public.mark_notifications_read(bigint[])
to authenticated;

-- Default for anything created later: not executable by anon.
alter default privileges in schema public revoke execute on functions from public, anon;
