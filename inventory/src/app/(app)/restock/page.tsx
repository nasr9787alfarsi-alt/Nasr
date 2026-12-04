"use client";
import clsx from "clsx";
import Link from "next/link";
import { useState } from "react";
import { Plus, Truck } from "lucide-react";
import { RequireRole } from "@/components/AppShell";
import { Badge, Card, EmptyState, LinkButton, PageHeader, PageLoader } from "@/components/ui";
import { fmtDate } from "@/lib/format";
import { useRestockOrders } from "@/lib/queries";
import { RESTOCK_COLOR as STATUS_COLOR } from "@/lib/format";


export default function RestockPage() {
  const [status, setStatus] = useState<string | null>(null);
  const { data = [], isLoading } = useRestockOrders(status);
  return (
    <RequireRole min="manager">
      <PageHeader title="Restock / Purchasing" subtitle="Create restock orders, mark them ordered, and receive them into stock"
        actions={<LinkButton href="/restock/new" variant="primary" icon={<Plus className="size-4" />}>New restock</LinkButton>} />
      <div className="mb-3 flex flex-wrap gap-2">
        {[null, "draft", "ordered", "received", "cancelled"].map((s) => (
          <button key={s ?? "all"} onClick={() => setStatus(s)} className={clsx("rounded-full px-3 py-1.5 text-sm font-semibold capitalize ring-1 ring-inset",
            status === s ? "bg-slate-900 text-white ring-slate-900" : "bg-white text-slate-700 ring-slate-300")}>{s ?? "All"}</button>
        ))}
      </div>
      <Card padded={false}>
        {isLoading ? <PageLoader /> : data.length === 0 ? (
          <EmptyState icon={<Truck className="size-12" />} title="No restock orders" text="Create one from a low-stock product or here." />
        ) : (
          <ul className="divide-y divide-slate-100">
            {data.map((o) => {
              const units = o.restock_items?.reduce((s, i) => s + i.quantity, 0) ?? 0;
              const cost = o.restock_items?.reduce((s, i) => s + i.quantity * Number(i.cost ?? 0), 0) ?? 0;
              return (
                <li key={o.id}>
                  <Link href={`/restock/${o.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2"><span className="font-mono font-semibold">{o.reference}</span><Badge color={STATUS_COLOR[o.status]} className="uppercase">{o.status}</Badge></div>
                      <div className="text-sm text-slate-500">{o.suppliers?.name ?? "No supplier"} · {o.restock_items?.length ?? 0} products · {units} units{cost > 0 && ` · cost ${cost.toFixed(2)}`}</div>
                    </div>
                    <div className="text-right text-xs text-slate-500">
                      <div>Created {fmtDate(o.created_at)}</div>
                      {o.expected_date && o.status !== "received" && <div>Expected {fmtDate(o.expected_date)}</div>}
                      {o.received_at && <div>Received {fmtDate(o.received_at)}</div>}
                    </div>
                  </Link>
                </li>
              );
            })}
          </ul>
        )}
      </Card>
    </RequireRole>
  );
}
