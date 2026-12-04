"use client";
import clsx from "clsx";
import { useMemo } from "react";
import { ArrowDownCircle, ArrowUpCircle, Lock } from "lucide-react";
import { fmtDateTime } from "@/lib/format";
import { useActiveStore, useLastActivity } from "@/lib/stores";
import type { StockLevel } from "@/lib/types";

/** Quantity per store (from per-location levels). Stores the user can't change are marked view-only. */
export function useStoreTotals(levels: StockLevel[]) {
  const { stores, active } = useActiveStore();
  return useMemo(() => {
    const byStore = new Map<string, { id: string | null; name: string; qty: number; locations: StockLevel[] }>();
    for (const l of levels) {
      if (l.quantity === 0) continue;
      const k = l.store_id ?? "none";
      const e = byStore.get(k) ?? { id: l.store_id, name: l.store_name ?? "Unassigned", qty: 0, locations: [] };
      e.qty += l.quantity; e.locations.push(l); byStore.set(k, e);
    }
    const rows = [...byStore.values()].map((r) => ({ ...r, mine: !!stores.find((s) => s.id === r.id)?.can_transact, active: r.id === active?.id }))
      .sort((a, b) => Number(b.active) - Number(a.active) || Number(b.mine) - Number(a.mine) || b.qty - a.qty);
    return { rows, activeQty: rows.find((r) => r.active)?.qty ?? 0, active };
  }, [levels, stores, active]);
}

export function StoreStockList({ levels, unit }: { levels: StockLevel[]; unit?: string }) {
  const { rows } = useStoreTotals(levels);
  if (!rows.length) return <p className="p-4 text-sm text-slate-500">Not in stock in any store.</p>;
  return (
    <ul className="divide-y divide-slate-100">
      {rows.map((r) => (
        <li key={r.id ?? "none"} className={clsx("px-4 py-2.5 text-sm", r.active && "bg-brand-50/50")}>
          <div className="flex items-center justify-between gap-2">
            <span className="flex items-center gap-1.5 font-semibold">
              {r.name}
              {r.active && <span className="rounded bg-brand-100 px-1.5 text-[11px] font-bold text-brand-700">YOUR STORE</span>}
              {!r.mine && <span title="View only — you can't change stock here" className="text-slate-400"><Lock className="size-3.5" /></span>}
            </span>
            <span className="text-base font-bold tabular">{r.qty}{unit && <span className="ml-1 text-xs font-medium text-slate-500">{unit}</span>}</span>
          </div>
          {r.locations.length > 1 || (r.locations[0] && r.locations[0].location_id !== r.id) ? (
            <div className="mt-0.5 text-xs text-slate-500">{r.locations.map((l) => `${l.location_label} ${l.quantity}`).join(" · ")}</div>
          ) : null}
        </li>
      ))}
    </ul>
  );
}

/** Last person who added / removed stock (user, quantity, store, Oman time). */
export function LastActivity({ productId, unit }: { productId: string; unit?: string }) {
  const { data } = useLastActivity(productId);
  const row = (kind: "add" | "remove") => {
    const by = kind === "add" ? data?.last_added_by : data?.last_removed_by;
    const qty = kind === "add" ? data?.last_added_qty : data?.last_removed_qty;
    const store = kind === "add" ? data?.last_added_store : data?.last_removed_store;
    const at = kind === "add" ? data?.last_added_at : data?.last_removed_at;
    return (
      <div className="flex gap-3 px-4 py-3">
        {kind === "add" ? <ArrowDownCircle className="mt-0.5 size-5 shrink-0 text-emerald-600" /> : <ArrowUpCircle className="mt-0.5 size-5 shrink-0 text-red-600" />}
        <div className="min-w-0 text-sm">
          <div className="text-xs font-semibold uppercase text-slate-500">{kind === "add" ? "Last added" : "Last removed"}</div>
          {by ? (
            <>
              <div><b>{by}</b> · {kind === "add" ? "+" : "−"}{qty} {unit}{store && <> · {store}</>}</div>
              <div className="text-xs text-slate-500">{fmtDateTime(at)} (Oman time)</div>
            </>
          ) : <div className="text-slate-400">No record yet</div>}
        </div>
      </div>
    );
  };
  return <div className="divide-y divide-slate-100" data-testid="last-activity">{row("add")}{row("remove")}</div>;
}
