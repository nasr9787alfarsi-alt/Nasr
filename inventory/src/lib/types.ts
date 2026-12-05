export type Role = "admin" | "manager" | "employee";
export type StockStatus = "in_stock" | "low_stock" | "critical_stock" | "out_of_stock";
export type MovementType = "initial" | "add" | "remove" | "transfer" | "adjust" | "receive";
export type RestockStatus = "draft" | "ordered" | "received" | "cancelled";
export type LocationKind = "warehouse" | "zone" | "rack" | "shelf" | "bin";

export interface Profile {
  id: string;
  name: string;
  email: string | null;
  role: Role;
  active: boolean;
  created_at: string;
  all_stores?: boolean;
}

export interface Settings {
  company_name: string;
  currency: string;
  allow_negative_stock: boolean;
  employees_can_create_products: boolean;
  expiry_warning_days?: number;
  backup_retention_days?: number;
}

export interface Category { id: string; name: string; created_at: string }
export interface Supplier { id: string; name: string; contact_name: string | null; phone: string | null; email: string | null; notes: string | null }

export interface LocationRow {
  id: string;
  parent_id: string | null;
  name: string;
  kind: LocationKind;
  sort_order: number;
  path: string;
  label: string;
  depth: number;
  root_id: string;
}

export interface Product {
  id: string;
  name: string;
  sku: string | null;
  barcode: string | null;
  barcode_format: string | null;
  barcode_source: "manufacturer" | "internal";
  barcode_normalized: string | null;
  category_id: string | null;
  image_url: string | null;
  current_stock: number;
  minimum_stock: number;
  location_id: string | null;
  purchase_price: number | null;
  selling_price: number | null;
  supplier_id: string | null;
  unit: string;
  notes: string | null;
  active: boolean;
  created_at: string;
  updated_at: string;
  category_name: string | null;
  location_path: string | null;
  location_label: string | null;
  supplier_name: string | null;
  status: StockStatus;
  stock_value: number;
  part_number: string | null;
  critical_stock: number;
  expiry_date: string | null;
  days_to_expiry: number | null;
  manufacturer: string | null;
  model: string | null;
}

export interface Movement {
  id: number;
  request_id: string | null;
  product_id: string;
  user_id: string | null;
  user_name: string | null;
  type: MovementType;
  quantity: number;
  delta: number;
  from_location_id: string | null;
  to_location_id: string | null;
  stock_before: number;
  stock_after: number;
  reason: string | null;
  notes: string | null;
  restock_order_id: string | null;
  reverses_id: number | null;
  created_at: string;
  source?: "app" | "excel" | "stock_count" | "system";
  reference?: string | null;
  product_name?: string;
  product_sku?: string | null;
  product_barcode?: string | null;
  from_location?: string | null;
  to_location?: string | null;
  from_store_id?: string | null;
  to_store_id?: string | null;
  store_name?: string | null;
  from_store_name?: string | null;
  to_store_name?: string | null;
  client_recorded_at?: string | null;
}

export interface StockLevel {
  id: number;
  product_id: string;
  location_id: string | null;
  quantity: number;
  location_label: string;
  location_path: string | null;
  store_id: string | null;
  store_name: string | null;
}

export interface Store { id: string; name: string; code: string | null; can_transact: boolean }

export interface LastActivity {
  product_id: string;
  last_added_by: string | null; last_added_qty: number | null; last_added_store: string | null; last_added_at: string | null;
  last_removed_by: string | null; last_removed_qty: number | null; last_removed_store: string | null; last_removed_at: string | null;
}

export interface MovementResult extends Movement {
  duplicate: boolean;
  product_name: string;
  minimum_stock?: number;
  status?: StockStatus;
}

export interface NotificationRow {
  id: number;
  kind: "low_stock" | "critical_stock" | "out_of_stock" | "restock_received" | "expiry" | "excel_sync" | "info";
  product_id: string | null;
  title: string;
  body: string | null;
  created_at: string;
  read?: boolean;
}

export interface RestockOrder {
  id: string;
  reference: string;
  supplier_id: string | null;
  status: RestockStatus;
  expected_date: string | null;
  notes: string | null;
  created_at: string;
  ordered_at: string | null;
  received_at: string | null;
  suppliers?: { name: string } | null;
  restock_items?: RestockItem[];
}

export interface RestockItem {
  id: string;
  restock_order_id: string;
  product_id: string;
  quantity: number;
  received_quantity: number;
  cost: number | null;
  products?: { name: string; sku: string | null; barcode: string | null; current_stock: number; minimum_stock: number } | null;
}

export interface DashboardSummary {
  products: number;
  total_items: number;
  low_stock: number;
  critical_stock?: number;
  out_of_stock: number;
  inventory_value: number;
  priced_products: number;
  movements_today: number;
  removed_today: number;
  added_today: number;
}

export interface DashboardStats {
  products: number;
  total_quantity: number;
  healthy: number;
  low_stock: number;
  critical_stock: number;
  out_of_stock: number;
  expiring_soon: number;
  inventory_value: number;
  days: number;
  series: { day: string; added: number; removed: number; movements: number }[];
  top_used: { id: string; name: string; unit: string; removed: number; movements: number }[];
  by_category: { category: string; healthy: number; low: number; critical: number; out: number; quantity: number }[];
  period_added: number;
  period_removed: number;
  period_movements: number;
  movements_by_source: Record<string, number>;
}

export interface Recommendation {
  product_id: string;
  name: string;
  sku: string | null;
  part_number: string | null;
  barcode: string | null;
  unit: string;
  supplier_id: string | null;
  supplier_name: string | null;
  current_stock: number;
  minimum_stock: number;
  critical_stock: number;
  status: StockStatus;
  on_order: number;
  removed_in_period: number;
  avg_daily: number;
  days_left: number | null;
  target_level: number;
  recommended: number;
  purchase_price: number | null;
}

export type StockCountStatus = "open" | "applied" | "cancelled";
export interface StockCount {
  id: string;
  reference: string;
  location_id: string | null;
  category_id: string | null;
  status: StockCountStatus;
  blind: boolean;
  notes: string | null;
  created_at: string;
  closed_at: string | null;
}
export interface StockCountLine {
  id: string;
  product_id: string;
  product_name: string;
  sku: string | null;
  part_number: string | null;
  barcode: string | null;
  unit: string;
  location_id: string | null;
  location_label: string;
  expected: number | null;
  current_qty: number | null;
  counted: number | null;
  difference: number | null;
  counted_by_name: string | null;
  counted_at: string | null;
  applied_delta: number | null;
}

export interface ExcelStatus {
  enabled: boolean;
  auth_mode: string | null;
  account: string | null;
  workbook_name: string | null;
  web_url: string | null;
  connected: boolean;
  has_refresh_token: boolean;
  subscription_expires_at: string | null;
  settle_seconds: number;
  allow_threshold_edits: boolean;
  inbox_enabled: boolean;
  default_user_id: string | null;
  syncing: boolean;
  last_run_at: string | null;
  last_success_at: string | null;
  last_error: string | null;
  last_error_at: string | null;
  consecutive_failures: number;
  next_attempt_at: string | null;
  pending: number;
  awaiting_writeback: number;
  products_to_push: number;
  history_rows: number;
  history_behind: number;
  applied_24h: number;
  rejected_24h: number;
  open_issues: number;
}
