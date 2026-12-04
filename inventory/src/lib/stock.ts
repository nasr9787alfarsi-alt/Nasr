"use client";
/**
 * Stock operations. Every call carries a request id (idempotency key) so a
 * double tap, a retry after a timeout, or an offline replay can never apply
 * the same change twice — the database returns the original movement instead.
 */
import { getSupabase } from "./supabase/client";
import { toAppError } from "./errors";
import type { MovementResult } from "./types";

/** Ask the server to push the change to Excel soon (fire-and-forget). */
let nudgeTimer: ReturnType<typeof setTimeout> | null = null;
export function nudgeExcelSync() {
  if (typeof window === "undefined") return;
  if (nudgeTimer) clearTimeout(nudgeTimer);
  nudgeTimer = setTimeout(() => {
    getSupabase().auth.getSession().then(({ data }) => {
      const token = data.session?.access_token;
      if (!token) return;
      fetch("/api/excel/nudge", { method: "POST", headers: { Authorization: `Bearer ${token}` } }).catch(() => {});
    });
  }, 400);
}

async function call(fn: string, args: Record<string, unknown>) {
  const { data, error } = await getSupabase().rpc(fn, args);
  if (error) throw toAppError(error);
  nudgeExcelSync();
  return data as MovementResult;
}

export interface StockOp {
  kind: "add" | "remove";
  productId: string;
  quantity: number;
  locationId?: string | null;
  notes?: string | null;
  requestId: string;
  /** When the technician did it (offline replays only). Stored for information; the server time is authoritative. */
  clientTime?: string | null;
  /** Technician's active store: without an explicit location, the database picks one inside this store. */
  storeId?: string | null;
}

export async function stockAdd(op: Omit<StockOp, "kind">): Promise<MovementResult> {
  return call("stock_add", {
    p_product_id: op.productId, p_quantity: op.quantity, p_location_id: op.locationId ?? null,
    p_notes: op.notes ?? null, p_request_id: op.requestId, p_client_time: op.clientTime ?? null, p_store_id: op.storeId ?? null,
  });
}

export async function stockRemove(op: Omit<StockOp, "kind">): Promise<MovementResult> {
  return call("stock_remove", {
    p_product_id: op.productId, p_quantity: op.quantity, p_location_id: op.locationId ?? null,
    p_notes: op.notes ?? null, p_request_id: op.requestId, p_client_time: op.clientTime ?? null, p_store_id: op.storeId ?? null,
  });
}

export function runStockOp(op: StockOp) {
  return op.kind === "add" ? stockAdd(op) : stockRemove(op);
}

export async function stockTransfer(p: { productId: string; from: string | null; to: string | null; quantity: number; notes?: string; requestId: string }) {
  return call("stock_transfer", {
    p_product_id: p.productId, p_from_location_id: p.from, p_to_location_id: p.to, p_quantity: p.quantity,
    p_notes: p.notes ?? null, p_request_id: p.requestId,
  });
}

export async function stockAdjust(p: { productId: string; delta: number; reason: string; locationId?: string | null; notes?: string; requestId: string }) {
  return call("stock_adjust", {
    p_product_id: p.productId, p_delta: p.delta, p_reason: p.reason, p_location_id: p.locationId ?? null,
    p_notes: p.notes ?? null, p_request_id: p.requestId,
  });
}

export async function stockUndo(movementId: number, requestId: string) {
  return call("stock_undo", { p_movement_id: movementId, p_request_id: requestId });
}
