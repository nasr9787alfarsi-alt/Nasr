/** Turn Supabase/PostgREST errors into a message a warehouse worker understands. */
export interface AppError {
  message: string;
  code?: string;
  details?: Record<string, unknown> | null;
  offline?: boolean;
}

export function toAppError(err: unknown): AppError {
  if (!err) return { message: "Unknown error" };
  if (typeof err === "string") return { message: err };
  const e = err as { message?: string; hint?: string; code?: string; details?: string | null; name?: string };
  const msg = e.message ?? String(err);
  if (/Failed to fetch|NetworkError|Load failed|fetch failed|network/i.test(msg)) {
    return { message: "No connection to the server. Check your internet.", code: "OFFLINE", offline: true };
  }
  let details: Record<string, unknown> | null = null;
  if (e.details) {
    try { details = JSON.parse(e.details); } catch { /* not JSON */ }
  }
  const code = e.hint || e.code;
  if (e.code === "23505" && !e.hint) {
    if (/barcode/.test(msg)) return { message: "This barcode is already used by another product.", code: "DUPLICATE_BARCODE" };
    if (/sku/.test(msg)) return { message: "This SKU is already used by another product.", code: "DUPLICATE_SKU" };
    return { message: "A record with this name already exists.", code: "DUPLICATE" };
  }
  if (e.code === "42501" && !e.hint) return { message: "You don't have permission to do this.", code: "FORBIDDEN" };
  if (e.code === "PGRST301" || /JWT expired/i.test(msg)) return { message: "Your session expired. Please sign in again.", code: "AUTH" };
  return { message: msg, code, details };
}

export function errorMessage(err: unknown) {
  return toAppError(err).message;
}
