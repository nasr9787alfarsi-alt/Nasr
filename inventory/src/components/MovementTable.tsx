"use client";
import clsx from "clsx";
import Link from "next/link";
import type { Movement } from "@/lib/types";
import { MOVEMENT_LABEL, fmtDate, fmtTime, signedQty } from "@/lib/format";
import { Badge } from "./ui";

const color = { add: "green", receive: "green", initial: "blue", remove: "red", transfer: "violet", adjust: "amber" } as const;

export function MovementBadge({ type }: { type: Movement["type"] }) {
  return <Badge color={color[type]}>{MOVEMENT_LABEL[type]}</Badge>;
}

export function SourceBadge({ m, className }: { m: Movement; className?: string }) {
  if (!m.source || m.source === "app") return null;
  return <Badge color={m.source === "excel" ? "green" : "violet"} className={className}>{m.source === "excel" ? "EXCEL" : "COUNT"}{m.reference ? ` · ${m.reference}` : ""}</Badge>;
}

/** "Store B · Bin B1" (location labels omit the store name). */
const place = (store?: string | null, loc?: string | null) => (store && loc && loc !== store ? `${store} · ${loc}` : store ?? loc ?? null);

function OfflineNote({ m }: { m: Movement }) {
  if (!m.client_recorded_at) return null;
  return <div className="text-xs text-amber-700">Done offline at {fmtDate(m.client_recorded_at).slice(0, 6)} {fmtTime(m.client_recorded_at)}, synced later</div>;
}

export function MovementTable({ rows, showProduct = true }: { rows: Movement[]; showProduct?: boolean }) {
  return (
    <>
      <ul className="divide-y divide-slate-100 md:hidden">
        {rows.map((m) => (
          <li key={m.id} className="flex items-start gap-3 py-3">
            <div className="w-14 shrink-0 text-xs text-slate-500">{fmtDate(m.created_at).slice(0, 6)}<br />{fmtTime(m.created_at)}</div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center gap-2"><MovementBadge type={m.type} />{m.reverses_id && <Badge>UNDO</Badge>}<SourceBadge m={m} /></div>
              {showProduct && <Link href={`/products/${m.product_id}`} className="mt-1 block truncate font-semibold" dir="auto">{m.product_name}</Link>}
              <div className="text-xs text-slate-500">
                <b className="font-semibold text-slate-700">{m.user_name ?? "System"}</b>{(m.from_location || m.to_location) && ` · ${place(m.from_store_name, m.from_location) ?? ""}${m.from_location && m.to_location ? " → " : ""}${place(m.to_store_name, m.to_location) ?? ""}`}
              </div>
              <OfflineNote m={m} />
              {(m.reason || m.notes) && <div className="text-xs text-slate-600" dir="auto">{[m.reason, m.notes].filter(Boolean).join(" — ")}</div>}
            </div>
            <div className="text-right">
              <div className={clsx("font-bold tabular", m.delta > 0 ? "text-emerald-600" : m.delta < 0 ? "text-red-600" : "text-violet-600")}>{signedQty(m.type, m.quantity, m.delta)}</div>
              <div className="text-xs tabular text-slate-400">{m.stock_before}→{m.stock_after}</div>
            </div>
          </li>
        ))}
      </ul>
      <div className="hidden overflow-x-auto md:block">
        <table className="w-full text-sm">
          <thead className="text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
            <tr className="border-b border-slate-200">
              <th className="py-2 pr-3">Date</th><th className="py-2 pr-3">Time</th>
              {showProduct && <><th className="py-2 pr-3">Product</th><th className="py-2 pr-3">Barcode</th></>}
              <th className="py-2 pr-3">Action</th><th className="py-2 pr-3 text-right">Qty</th><th className="py-2 pr-3 text-right">Stock</th>
              <th className="py-2 pr-3">From</th><th className="py-2 pr-3">To</th><th className="py-2 pr-3">User</th><th className="py-2">Notes</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((m) => (
              <tr key={m.id} className="align-top">
                <td className="whitespace-nowrap py-2 pr-3">{fmtDate(m.created_at)}</td>
                <td className="whitespace-nowrap py-2 pr-3 text-slate-500">{fmtTime(m.created_at)}</td>
                {showProduct && <>
                  <td className="py-2 pr-3"><Link href={`/products/${m.product_id}`} className="font-semibold hover:text-brand-700" dir="auto">{m.product_name}</Link></td>
                  <td className="py-2 pr-3 font-mono text-xs">{m.product_barcode ?? "—"}</td>
                </>}
                <td className="py-2 pr-3"><MovementBadge type={m.type} />{m.reverses_id && <Badge className="ml-1">UNDO</Badge>}<SourceBadge m={m} className="ml-1" /></td>
                <td className={clsx("py-2 pr-3 text-right font-bold tabular", m.delta > 0 ? "text-emerald-600" : m.delta < 0 ? "text-red-600" : "text-violet-600")}>{signedQty(m.type, m.quantity, m.delta)}</td>
                <td className="whitespace-nowrap py-2 pr-3 text-right tabular text-slate-500">{m.stock_before} → {m.stock_after}</td>
                <td className="py-2 pr-3 text-slate-600">{place(m.from_store_name, m.from_location) ?? "—"}</td>
                <td className="py-2 pr-3 text-slate-600">{place(m.to_store_name, m.to_location) ?? "—"}</td>
                <td className="py-2 pr-3">{m.user_name ?? "System"}<OfflineNote m={m} /></td>
                <td className="py-2 text-slate-600" dir="auto">{[m.reason, m.notes].filter(Boolean).join(" — ") || ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
