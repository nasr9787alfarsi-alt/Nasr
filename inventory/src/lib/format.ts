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

/** All dates and times are shown in the stores' local time (Oman), whatever the phone is set to. */
export const TIME_ZONE = process.env.NEXT_PUBLIC_TIME_ZONE || "Asia/Muscat";

export function fmtDate(iso: string | null | undefined) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric", timeZone: TIME_ZONE });
}
export function fmtTime(iso: string | null | undefined) {
  if (!iso) return "—";
  return new Date(iso).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: TIME_ZONE });
}

/** Calendar date (y, m 1-12, d, weekday 0=Sun) of an instant in TIME_ZONE. */
export function zonedDate(at: Date = new Date()) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: TIME_ZONE, year: "numeric", month: "numeric", day: "numeric", weekday: "short" })
    .formatToParts(at).map((x) => [x.type, x.value]));
  return { y: Number(p.year), m: Number(p.month), d: Number(p.day), weekday: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(p.weekday) };
}

/** The instant of local midnight of y-m-d in TIME_ZONE (handles any UTC offset). */
export function zonedMidnight(y: number, m: number, d: number): Date {
  const guess = Date.UTC(y, m - 1, d);
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: TIME_ZONE, hourCycle: "h23", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric" })
    .formatToParts(new Date(guess)).map((x) => [x.type, x.value]));
  const asLocal = Date.UTC(Number(p.year), Number(p.month) - 1, Number(p.day), Number(p.hour), Number(p.minute));
  return new Date(guess - (asLocal - guess));
}

/** Local midnight `daysAgo` days before today (0 = today) as ISO. */
export function zonedDayStartISO(daysAgo = 0) {
  const t = zonedDate();
  return zonedMidnight(t.y, t.m, t.d - daysAgo).toISOString();
}

/** "YYYY-MM-DD" (a date picked in the UI) -> ISO of that local midnight. */
export function zonedDateInputISO(v: string) {
  const [y, m, d] = v.split("-").map(Number);
  return zonedMidnight(y, m, d).toISOString();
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
