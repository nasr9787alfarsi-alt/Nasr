export type Role = "admin" | "manager" | "employee";
export type StockStatus = "in_stock" | "low_stock" | "out_of_stock";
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
}

export interface Settings {
  company_name: string;
  currency: string;
  allow_negative_stock: boolean;
  employees_can_create_products: boolean;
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
  product_name?: string;
  product_sku?: string | null;
  product_barcode?: string | null;
  from_location?: string | null;
  to_location?: string | null;
}

export interface StockLevel {
  id: number;
  product_id: string;
  location_id: string | null;
  quantity: number;
  location_label: string;
  location_path: string | null;
}

export interface MovementResult extends Movement {
  duplicate: boolean;
  product_name: string;
  minimum_stock?: number;
  status?: StockStatus;
}

export interface NotificationRow {
  id: number;
  kind: "low_stock" | "out_of_stock" | "restock_received" | "info";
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
  out_of_stock: number;
  inventory_value: number;
  priced_products: number;
  movements_today: number;
  removed_today: number;
  added_today: number;
}
