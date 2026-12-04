"use client";
import clsx from "clsx";
import Link from "next/link";
import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { toast } from "sonner";
import { Lightbulb, Plus, Truck } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { Badge, Button, Card, EmptyState, ErrorBox, Input, LinkButton, PageHeader, PageLoader, Select, StatusBadge } from "@/components/ui";
import { fmtDate } from "@/lib/format";
import { useRecommendations, useRestockOrders } from "@/lib/queries";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { RESTOCK_COLOR as STATUS_COLOR } from "@/lib/format";


export default function RestockPage() {
  return <RequirePermission perm="restock.manage"><Suspense fallback={<PageLoader />}><RestockInner /></Suspense></RequirePermission>;
}

function RestockInner() {
  const params = useSearchParams();
  const router = useRouter();
  const tab = params.get("tab") === "recommendations" ? "recommendations" : "orders";
  return (
    <>
      <PageHeader title="Restock / Purchasing" subtitle="Create restock orders, mark them ordered, and receive them into stock"
        actions={<LinkButton href="/restock/new" variant="primary" icon={<Plus className="size-4" />}>New restock</LinkButton>} />
      <div className="mb-4 flex gap-1 border-b border-slate-200">
        {([["orders", "Orders"], ["recommendations", "Recommendations"]] as const).map(([k, l]) => (
          <button key={k} onClick={() => router.replace(k === "orders" ? "/restock" : "/restock?tab=recommendations")}
            className={clsx("px-3 py-2 text-sm font-semibold", tab === k ? "border-b-2 border-brand-600 text-brand-700" : "text-slate-500")}>{l}</button>
        ))}
      </div>
      {tab === "orders" ? <Orders /> : <Recommendations />}
    </>
  );
}

function Recommendations() {
  const router = useRouter();
  const [days, setDays] = useState(30);
  const { data, isLoading, error, refetch } = useRecommendations(true, days);
  const [qty, setQty] = useState<Record<string, number>>({});
  const [sel, setSel] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!data) return;
    setQty(Object.fromEntries(data.map((r) => [r.product_id, r.recommended])));
    setSel(new Set(data.filter((r) => r.status !== "in_stock").map((r) => r.product_id)));
  }, [data]);
  async function create() {
    const items = [...sel].map((id) => ({ product_id: id, quantity: qty[id] ?? 0 })).filter((i) => i.quantity > 0);
    if (!items.length) return toast.error("Select at least one product with a quantity.");
    setBusy(true);
    const { data: orders, error } = await getSupabase().rpc("restock_create_drafts", { p_items: items });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    const list = orders as { id: string; reference: string }[];
    toast.success(`Created ${list.length} draft order${list.length === 1 ? "" : "s"} (one per supplier): ${list.map((o) => o.reference).join(", ")}`);
    refetch();
    if (list.length === 1) router.push(`/restock/${list[0].id}`); else router.replace("/restock");
  }
  if (isLoading) return <PageLoader />;
  if (error) return <ErrorBox error={error} onRetry={() => refetch()} />;
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-3 text-sm text-slate-600">
        <Lightbulb className="size-4 text-amber-500" />
        <span className="flex-1">Products below their levels, or that will run out within 14 days at the current usage rate. Suggested quantity = target level − stock − already on order.</span>
        <label className="flex items-center gap-2">Usage over
          <span className="w-32"><Select className="h-9" value={days} onChange={(e) => setDays(Number(e.target.value))}>
            {[14, 30, 60, 90].map((d) => <option key={d} value={d}>{d} days</option>)}
          </Select></span></label>
      </div>
      <Card padded={false}>
        {!data?.length ? <EmptyState icon={<Truck className="size-12" />} title="Nothing to reorder" text="Every product is above its minimum level and not running out soon." /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left text-xs text-slate-500">
                <tr><th className="px-3 py-2"><input type="checkbox" aria-label="Select all" checked={sel.size === data.length}
                  onChange={(e) => setSel(e.target.checked ? new Set(data.map((r) => r.product_id)) : new Set())} /></th>
                  <th className="px-2 py-2">Product</th><th className="px-2 py-2">Supplier</th><th className="px-2 py-2 text-right">Stock</th>
                  <th className="px-2 py-2 text-right">Min</th><th className="px-2 py-2 text-right">On order</th><th className="px-2 py-2 text-right">Use / day</th>
                  <th className="px-2 py-2 text-right">Days left</th><th className="px-3 py-2 text-right">Order qty</th></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.map((r) => (
                  <tr key={r.product_id}>
                    <td className="px-3 py-2"><input type="checkbox" aria-label={`Select ${r.name}`} checked={sel.has(r.product_id)}
                      onChange={(e) => { const n = new Set(sel); if (e.target.checked) n.add(r.product_id); else n.delete(r.product_id); setSel(n); }} /></td>
                    <td className="px-2 py-2"><Link href={`/products/${r.product_id}`} className="font-medium hover:underline" dir="auto">{r.name}</Link>
                      <div className="flex items-center gap-2"><StatusBadge status={r.status} /><span className="font-mono text-xs text-slate-500">{r.part_number || r.sku}</span></div></td>
                    <td className="px-2 py-2 text-slate-600">{r.supplier_name ?? <span className="text-slate-400">none</span>}</td>
                    <td className="px-2 py-2 text-right tabular-nums">{r.current_stock}</td>
                    <td className="px-2 py-2 text-right tabular-nums">{r.minimum_stock}</td>
                    <td className="px-2 py-2 text-right tabular-nums">{r.on_order || "–"}</td>
                    <td className="px-2 py-2 text-right tabular-nums">{Number(r.avg_daily) ? Number(r.avg_daily).toFixed(1) : "–"}</td>
                    <td className={clsx("px-2 py-2 text-right tabular-nums", r.days_left !== null && Number(r.days_left) < 7 && "font-semibold text-red-700")}>{r.days_left ?? "–"}</td>
                    <td className="px-3 py-1.5 text-right"><div className="ml-auto w-24"><Input type="number" min={0} className="h-9 text-right" value={qty[r.product_id] ?? 0}
                      onChange={(e) => setQty({ ...qty, [r.product_id]: Math.max(0, Number(e.target.value) || 0) })} aria-label={`Order quantity ${r.name}`} /></div></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
      {!!data?.length && <Button loading={busy} disabled={!sel.size} onClick={create}>Create draft orders ({sel.size})</Button>}
    </div>
  );
}

function Orders() {
  const [status, setStatus] = useState<string | null>(null);
  const { data = [], isLoading } = useRestockOrders(status);
  return (
    <>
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
    </>
  );
}
