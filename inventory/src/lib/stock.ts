"use client";
/**
 * Stock operations. Every call carries a request id (idempotency key) so a
 * double tap, a retry after a timeout, or an offline replay can never apply
 * the same change twice — the database returns the original movement instead.
 */
import { getSupabase } from "./supabase/client";
import { toAppError } from "./errors";
import type { MovementResult } from "./types";

export interface StockOp {
  kind: "add" | "remove";
  productId: string;
  quantity: number;
  locationId?: string | null;
  notes?: string | null;
  requestId: string;
}

export async function stockAdd(op: Omit<StockOp, "kind">): Promise<MovementResult> {
  const { data, error } = await getSupabase().rpc("stock_add", {
    p_product_id: op.productId, p_quantity: op.quantity, p_location_id: op.locationId ?? null,
    p_notes: op.notes ?? null, p_request_id: op.requestId,
  });
  if (error) throw toAppError(error);
  return data as MovementResult;
}

export async function stockRemove(op: Omit<StockOp, "kind">): Promise<MovementResult> {
  const { data, error } = await getSupabase().rpc("stock_remove", {
    p_product_id: op.productId, p_quantity: op.quantity, p_location_id: op.locationId ?? null,
    p_notes: op.notes ?? null, p_request_id: op.requestId,
  });
  if (error) throw toAppError(error);
  return data as MovementResult;
}

export function runStockOp(op: StockOp) {
  return op.kind === "add" ? stockAdd(op) : stockRemove(op);
}

export async function stockTransfer(p: { productId: string; from: string | null; to: string | null; quantity: number; notes?: string; requestId: string }) {
  const { data, error } = await getSupabase().rpc("stock_transfer", {
    p_product_id: p.productId, p_from_location_id: p.from, p_to_location_id: p.to, p_quantity: p.quantity,
    p_notes: p.notes ?? null, p_request_id: p.requestId,
  });
  if (error) throw toAppError(error);
  return data as MovementResult;
}

export async function stockAdjust(p: { productId: string; delta: number; reason: string; locationId?: string | null; notes?: string; requestId: string }) {
  const { data, error } = await getSupabase().rpc("stock_adjust", {
    p_product_id: p.productId, p_delta: p.delta, p_reason: p.reason, p_location_id: p.locationId ?? null,
    p_notes: p.notes ?? null, p_request_id: p.requestId,
  });
  if (error) throw toAppError(error);
  return data as MovementResult;
}

export async function stockUndo(movementId: number, requestId: string) {
  const { data, error } = await getSupabase().rpc("stock_undo", { p_movement_id: movementId, p_request_id: requestId });
  if (error) throw toAppError(error);
  return data as MovementResult;
}
