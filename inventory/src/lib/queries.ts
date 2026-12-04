"use client";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { get, set } from "idb-keyval";
import { getSupabase } from "./supabase/client";
import { toAppError } from "./errors";
import { lookupKeys } from "./barcode";
import type {
  Category, DashboardStats, DashboardSummary, Recommendation, LocationRow, Movement, NotificationRow, Product, Profile, RestockOrder, StockLevel, Supplier,
} from "./types";

const sb = () => getSupabase();
async function unwrap<T>(p: PromiseLike<{ data: T | null; error: unknown }>): Promise<T> {
  const { data, error } = await p;
  if (error) throw toAppError(error);
  return data as T;
}

export const qk = {
  products: ["products"] as const,
  product: (id: string) => ["product", id] as const,
  movements: ["movements"] as const,
  dashboard: ["dashboard"] as const,
  notifications: ["notifications"] as const,
};

/** Invalidate everything that depends on stock after a change. */
export function useInvalidateStock() {
  const qc = useQueryClient();
  return () => {
    for (const k of ["products", "product", "movements", "dashboard", "notifications", "levels", "low-stock", "reports"]) {
      qc.invalidateQueries({ queryKey: [k] });
    }
  };
}

// ----------------------------------------------------------- products ------
export interface ProductFilters {
  q?: string; status?: string | null; categoryId?: string | null; locationId?: string | null;
  includeArchived?: boolean; limit?: number; offset?: number;
}

export function searchProducts(f: ProductFilters) {
  return unwrap<Product[]>(sb().rpc("search_products", {
    p_query: f.q || null, p_status: f.status || null, p_category_id: f.categoryId || null,
    p_location_id: f.locationId || null, p_include_archived: !!f.includeArchived,
    p_limit: f.limit ?? 50, p_offset: f.offset ?? 0,
  }));
}

export function useProducts(f: ProductFilters) {
  return useQuery({ queryKey: ["products", f], queryFn: () => searchProducts(f), placeholderData: (prev) => prev });
}

export function useProduct(id: string | undefined) {
  return useQuery({
    queryKey: ["product", id],
    enabled: !!id,
    queryFn: () => unwrap<Product>(sb().from("product_overview").select("*").eq("id", id!).single()),
  });
}

export function useStockLevels(productId: string | undefined) {
  return useQuery({
    queryKey: ["levels", productId],
    enabled: !!productId,
    queryFn: () => unwrap<StockLevel[]>(sb().from("stock_level_overview").select("*").eq("product_id", productId!).order("quantity", { ascending: false })),
  });
}

// --- offline catalog (barcode lookups keep working with bad signal) ---------
const CATALOG_KEY = "inv.catalog";
type CatalogEntry = Pick<Product, "id" | "name" | "sku" | "part_number" | "barcode" | "barcode_normalized" | "current_stock" | "minimum_stock" | "critical_stock" | "location_label" | "image_url" | "unit" | "status">;

export async function refreshCatalog() {
  const all: CatalogEntry[] = [];
  for (let from = 0; ; from += 1000) {
    const page = await unwrap<CatalogEntry[]>(sb().from("product_overview")
      .select("id,name,sku,part_number,barcode,barcode_normalized,current_stock,minimum_stock,critical_stock,location_label,image_url,unit,status")
      .eq("active", true).order("name").range(from, from + 999));
    all.push(...page);
    if (page.length < 1000) break;
  }
  await set(CATALOG_KEY, { at: new Date().toISOString(), items: all });
  return all.length;
}

export async function findInCatalog(code: string, format?: string | null): Promise<CatalogEntry | null> {
  const cat = (await get(CATALOG_KEY)) as { items: CatalogEntry[] } | undefined;
  if (!cat) return null;
  const keys = lookupKeys(code, format);
  const c = code.trim().toLowerCase();
  return cat.items.find((p) => (p.barcode_normalized && keys.includes(p.barcode_normalized)) || (p.sku && p.sku.toLowerCase() === c)
    || (p.part_number && p.part_number.toLowerCase() === c)) ?? null;
}

/**
 * Find a product by scanned code: barcode (any equivalent form) or, failing
 * that, exact SKU (internal labels). Falls back to the offline catalog.
 */
export async function findByCode(code: string, format?: string | null): Promise<{ product: Product | null; fromCache: boolean }> {
  try {
    const keys = lookupKeys(code, format);
    let rows = await unwrap<Product[]>(sb().from("product_overview").select("*").in("barcode_normalized", keys).limit(1));
    const exact = code.trim().replace(/[%_\\]/g, "\\$&");
    if (!rows.length) {
      rows = await unwrap<Product[]>(sb().from("product_overview").select("*").ilike("sku", exact).limit(1));
    }
    if (!rows.length) {
      rows = await unwrap<Product[]>(sb().from("product_overview").select("*").ilike("part_number", exact).limit(1));
    }
    return { product: rows[0] ?? null, fromCache: false };
  } catch (e) {
    if ((e as { offline?: boolean }).offline) {
      const c = await findInCatalog(code, format);
      return { product: (c as Product | null) ?? null, fromCache: true };
    }
    throw e;
  }
}

// ----------------------------------------------------------- reference -----
export function useCategories() {
  return useQuery({ queryKey: ["categories"], staleTime: 60_000,
    queryFn: () => unwrap<Category[]>(sb().from("categories").select("*").order("name")) });
}
export function useSuppliers() {
  return useQuery({ queryKey: ["suppliers"], staleTime: 60_000,
    queryFn: () => unwrap<Supplier[]>(sb().from("suppliers").select("*").order("name")) });
}
export function useLocations() {
  return useQuery({ queryKey: ["locations"], staleTime: 60_000,
    queryFn: async () => {
      const rows = await unwrap<LocationRow[]>(sb().from("location_paths").select("*"));
      return rows.sort((a, b) => a.path.localeCompare(b.path, undefined, { numeric: true }));
    } });
}
export function useProfiles() {
  return useQuery({ queryKey: ["profiles"],
    queryFn: () => unwrap<Profile[]>(sb().from("profiles").select("*").order("created_at")) });
}

// ----------------------------------------------------------- movements -----
export interface MovementFilters {
  productId?: string; type?: string | null; from?: string | null; to?: string | null; userId?: string | null; source?: string | null;
  storeId?: string | null;
  q?: string; limit?: number; offset?: number;
}
export async function fetchMovements(f: MovementFilters): Promise<{ rows: Movement[]; count: number }> {
  let q = sb().from("movement_overview").select("*", { count: "exact" }).order("created_at", { ascending: false });
  if (f.productId) q = q.eq("product_id", f.productId);
  if (f.type) q = q.eq("type", f.type);
  if (f.userId) q = q.eq("user_id", f.userId);
  if (f.source) q = q.eq("source", f.source);
  if (f.storeId) q = q.or(`from_store_id.eq.${f.storeId},to_store_id.eq.${f.storeId}`);
  if (f.from) q = q.gte("created_at", f.from);
  if (f.to) q = q.lt("created_at", f.to);
  if (f.q) {
    const s = f.q.replace(/[,()*%\\]/g, " ").trim();
    if (s) q = q.or(`product_name.ilike.*${s}*,product_sku.ilike.*${s}*,product_barcode.ilike.*${s}*,product_part_number.ilike.*${s}*,user_name.ilike.*${s}*,reference.ilike.*${s}*`);
  }
  const limit = f.limit ?? 50, offset = f.offset ?? 0;
  const { data, error, count } = await q.range(offset, offset + limit - 1);
  if (error) throw toAppError(error);
  return { rows: (data ?? []) as Movement[], count: count ?? 0 };
}
export function useMovements(f: MovementFilters) {
  return useQuery({ queryKey: ["movements", f], queryFn: () => fetchMovements(f), placeholderData: (p) => p });
}

// ----------------------------------------------------------- dashboard -----
export function useDashboard() {
  return useQuery({ queryKey: ["dashboard"], refetchInterval: 60_000,
    queryFn: () => unwrap<DashboardSummary>(sb().rpc("dashboard_summary")) });
}

export function useDashboardStats(f: { locationId?: string | null; categoryId?: string | null; days: number }) {
  return useQuery({ queryKey: ["dashboard", "stats", f], refetchInterval: 60_000, placeholderData: (p) => p,
    queryFn: () => unwrap<DashboardStats>(sb().rpc("dashboard_stats", { p_location_id: f.locationId || null, p_category_id: f.categoryId || null, p_days: f.days })) });
}

export function useRecommendations(enabled = true, days = 30) {
  return useQuery({ queryKey: ["dashboard", "recommendations", days], enabled,
    queryFn: () => unwrap<Recommendation[]>(sb().rpc("restock_recommendations", { p_days: days })) });
}

export function useLowStock(limit = 100) {
  return useQuery({ queryKey: ["low-stock", limit],
    queryFn: async () => {
      const [low, crit, out] = await Promise.all([
        searchProducts({ status: "low_stock", limit }),
        searchProducts({ status: "critical_stock", limit }),
        searchProducts({ status: "out_of_stock", limit }),
      ]);
      return [...out, ...crit, ...low];
    } });
}

// ------------------------------------------------------- notifications -----
export function useNotifications(userId: string | undefined) {
  return useQuery({
    queryKey: ["notifications", userId], enabled: !!userId, refetchInterval: 60_000,
    queryFn: async () => {
      const [items, reads] = await Promise.all([
        unwrap<NotificationRow[]>(sb().from("notifications").select("*").order("created_at", { ascending: false }).limit(100)),
        unwrap<{ notification_id: number }[]>(sb().from("notification_reads").select("notification_id").eq("user_id", userId!)),
      ]);
      const read = new Set(reads.map((r) => r.notification_id));
      return items.map((n) => ({ ...n, read: read.has(n.id) }));
    },
  });
}

// ------------------------------------------------------------ restock ------
export function useRestockOrders(status?: string | null) {
  return useQuery({ queryKey: ["restock", status],
    queryFn: () => {
      let q = sb().from("restock_orders").select("*, suppliers(name), restock_items(id, quantity, received_quantity, cost)").order("created_at", { ascending: false }).limit(200);
      if (status) q = q.eq("status", status);
      return unwrap<RestockOrder[]>(q);
    } });
}
export function useRestockOrder(id: string | undefined) {
  return useQuery({ queryKey: ["restock-order", id], enabled: !!id,
    queryFn: () => unwrap<RestockOrder>(sb().from("restock_orders")
      .select("*, suppliers(name), restock_items(*, products(name, sku, barcode, current_stock, minimum_stock))").eq("id", id!).single()) });
}

/** All matching products (pages through the 500-row API limit) — for exports. */
export async function searchAllProducts(f: ProductFilters) {
  const out: Product[] = [];
  for (let offset = 0; ; offset += 500) {
    const page = await searchProducts({ ...f, limit: 500, offset });
    out.push(...page);
    if (page.length < 500) return out;
  }
}

/** All movements for a filter (pages of 1000) — for exports. */
export async function fetchAllMovements(f: MovementFilters) {
  const out: Movement[] = [];
  for (let offset = 0; ; offset += 1000) {
    const { rows } = await fetchMovements({ ...f, limit: 1000, offset });
    out.push(...rows);
    if (rows.length < 1000 || out.length >= 50_000) return out;
  }
}
