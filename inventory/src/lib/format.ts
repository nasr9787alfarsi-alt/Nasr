import type { MovementType, StockStatus } from "./types";

export const fmtInt = (n: number | null | undefined) => (n ?? 0).toLocaleString("en-US");

export function fmtMoney(n: number | null | undefined, currency = "USD") {
  if (n === null || n === undefined) return "—";
  try {
    return new Intl.NumberFormat("en-US", { style: "currency", currency, maximumFractionDigits: 3, minimumFractionDigits: 2 }).format(Number(n));
  } catch {
    return `${Number(n).toFixed(2)} ${currency}`;
  }
}

export function fmtDate(iso: string | null | undefined) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" });
}
export function fmtTime(iso: string | null | undefined) {
  if (!iso) return "—";
  return new Date(iso).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
}
export function fmtDateTime(iso: string | null | undefined) {
  if (!iso) return "—";
  return `${fmtDate(iso)} ${fmtTime(iso)}`;
}
export function timeAgo(iso: string) {
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
  if (s < 86400 * 7) return `${Math.floor(s / 86400)}d ago`;
  return fmtDate(iso);
}

export const STATUS_LABEL: Record<StockStatus, string> = {
  in_stock: "In Stock",
  low_stock: "Low Stock",
  critical_stock: "Critical",
  out_of_stock: "Out of Stock",
};

export const MOVEMENT_LABEL: Record<MovementType, string> = {
  initial: "INITIAL",
  add: "ADD",
  remove: "REMOVE",
  transfer: "TRANSFER",
  adjust: "ADJUST",
  receive: "RECEIVE",
};

export function signedQty(type: MovementType, quantity: number, delta: number) {
  if (type === "transfer") return `⇄ ${quantity}`;
  return delta > 0 ? `+${delta}` : `${delta}`;
}

export function newRequestId() {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  // RFC4122 v4 fallback (very old Safari)
  return "10000000-1000-4000-8000-100000000000".replace(/[018]/g, (c) =>
    (Number(c) ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (Number(c) / 4)))).toString(16));
}

export const RESTOCK_COLOR = { draft: "slate", ordered: "blue", received: "green", cancelled: "red" } as const;

export const SOURCE_LABEL: Record<string, string> = { app: "App", excel: "Excel", stock_count: "Stock-take", system: "System" };
