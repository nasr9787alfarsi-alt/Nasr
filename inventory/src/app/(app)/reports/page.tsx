"use client";
import clsx from "clsx";
import Link from "next/link";
import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { RequirePermission } from "@/components/AppShell";
import { ExportMenu } from "@/components/ExportMenu";
import { MovementTable } from "@/components/MovementTable";
import { Card, EmptyState, PageHeader, PageLoader, Stat, StatusBadge } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { toAppError } from "@/lib/errors";
import { MOVEMENT_LABEL, STATUS_LABEL, fmtDate, fmtInt, fmtMoney, fmtTime } from "@/lib/format";
import { fetchAllMovements, searchAllProducts, useDashboard, useMovements } from "@/lib/queries";
import type { Movement, Product } from "@/lib/types";

type Tab = "inventory" | "low" | "movements" | "activity" | "value";
const TABS: [Tab, string][] = [["inventory", "Inventory"], ["low", "Low Stock"], ["movements", "Movements"], ["activity", "Product Activity"], ["value", "Inventory Value"]];

const productCols = (currency: string) => [
  { header: "Name", value: (p: Product) => p.name, width: 32 }, { header: "SKU", value: (p: Product) => p.sku },
  { header: "Barcode", value: (p: Product) => p.barcode, width: 16 }, { header: "Category", value: (p: Product) => p.category_name },
  { header: "Location", value: (p: Product) => p.location_path, width: 28 }, { header: "Stock", value: (p: Product) => p.current_stock, width: 8 },
  { header: "Minimum", value: (p: Product) => p.minimum_stock, width: 8 }, { header: "Status", value: (p: Product) => STATUS_LABEL[p.status] },
  { header: `Purchase price (${currency})`, value: (p: Product) => p.purchase_price }, { header: `Value (${currency})`, value: (p: Product) => Number(p.stock_value) },
];

export default function ReportsPage() {
  const [tab, setTab] = useState<Tab>("inventory");
  return (
    <RequirePermission perm="reports.view">
      <PageHeader title="Reports" subtitle="Export any report to CSV, Excel or PDF" />
      <div className="mb-4 flex gap-2 overflow-x-auto pb-1">
        {TABS.map(([t, l]) => (
          <button key={t} onClick={() => setTab(t)} className={clsx("shrink-0 rounded-full px-4 py-2 text-sm font-semibold ring-1 ring-inset",
            tab === t ? "bg-slate-900 text-white ring-slate-900" : "bg-white text-slate-700 ring-slate-300")}>{l}</button>
        ))}
      </div>
      {tab === "inventory" && <InventoryReport />}
      {tab === "low" && <LowStockReport />}
      {tab === "movements" && <MovementReport />}
      {tab === "activity" && <ActivityReport />}
      {tab === "value" && <ValueReport />}
    </RequirePermission>
  );
}

function useAll(status?: string) {
  return useQuery({ queryKey: ["reports", "products", status ?? "all"], queryFn: () => searchAllProducts({ status: status ?? null }) });
}

function ProductTable({ rows, showValue }: { rows: Product[]; showValue?: string }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="text-left text-xs font-semibold uppercase text-slate-500">
          <tr className="border-b border-slate-200"><th className="py-2 pr-3">Product</th><th className="py-2 pr-3">SKU</th><th className="py-2 pr-3 text-right">Stock</th><th className="py-2 pr-3 text-right">Min</th><th className="py-2 pr-3">Status</th>{showValue && <th className="py-2 text-right">Value</th>}</tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.map((p) => (
            <tr key={p.id}>
              <td className="py-2 pr-3"><Link href={`/products/${p.id}`} className="font-medium hover:text-brand-700" dir="auto">{p.name}</Link></td>
              <td className="py-2 pr-3 font-mono text-xs">{p.sku ?? "—"}</td>
              <td className="py-2 pr-3 text-right font-bold tabular">{p.current_stock}</td>
              <td className="py-2 pr-3 text-right tabular text-slate-500">{p.minimum_stock}</td>
              <td className="py-2 pr-3"><StatusBadge status={p.status} /></td>
              {showValue && <td className="py-2 text-right tabular">{fmtMoney(Number(p.stock_value), showValue)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function InventoryReport() {
  const { settings } = useAuth();
  const cur = settings?.currency ?? "USD";
  const { data, isLoading } = useAll();
  return (
    <Card title={`Inventory report — ${data?.length ?? 0} products`}
      actions={<ExportMenu name="inventory-report" title="Inventory Report" subtitle={settings?.company_name} columns={productCols(cur)} load={() => searchAllProducts({})}
        summary={data ? [["Products", fmtInt(data.length)], ["Units", fmtInt(data.reduce((s, p) => s + p.current_stock, 0))]] : []} />}>
      {isLoading ? <PageLoader /> : !data?.length ? <EmptyState title="No products" /> : <ProductTable rows={data} />}
    </Card>
  );
}

function LowStockReport() {
  const { settings } = useAuth();
  const cur = settings?.currency ?? "USD";
  const { data: low = [], isLoading: l1 } = useAll("low_stock");
  const { data: out = [], isLoading: l2 } = useAll("out_of_stock");
  const { data: crit = [], isLoading: l3 } = useAll("critical_stock");
  const rows = [...out, ...crit, ...low];
  const cols = [...productCols(cur), { header: "Supplier", value: (p: Product) => p.supplier_name }, { header: "Suggested order", value: (p: Product) => Math.max(1, p.minimum_stock * 2 - p.current_stock) }];
  return (
    <Card title={`Low stock — ${rows.length} products need reordering`}
      actions={<ExportMenu name="low-stock-report" title="Low Stock Report" subtitle={settings?.company_name} columns={cols} load={async () => rows} />}>
      {l1 || l2 || l3 ? <PageLoader /> : !rows.length ? <EmptyState title="Nothing to reorder" /> : <ProductTable rows={rows} />}
    </Card>
  );
}

function MovementReport() {
  const { settings } = useAuth();
  const [days, setDays] = useState(7);
  const from = useMemo(() => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - (days - 1)); return d.toISOString(); }, [days]);
  const { data, isLoading } = useMovements({ from, limit: 100 });
  return (
    <Card title="Movement report" actions={<>
      <select value={days} onChange={(e) => setDays(+e.target.value)} className="h-9 rounded-lg border border-slate-300 px-2 text-sm">
        <option value={1}>Today</option><option value={7}>7 days</option><option value={30}>30 days</option><option value={90}>90 days</option>
      </select>
      <ExportMenu<Movement> name="movement-report" title="Movement Report" subtitle={`${settings?.company_name ?? ""} · last ${days} day(s)`} load={() => fetchAllMovements({ from })}
        columns={[
          { header: "Date", value: (m) => fmtDate(m.created_at) }, { header: "Time", value: (m) => fmtTime(m.created_at) },
          { header: "Product", value: (m) => m.product_name, width: 30 }, { header: "Barcode", value: (m) => m.product_barcode },
          { header: "Action", value: (m) => MOVEMENT_LABEL[m.type] }, { header: "Qty", value: (m) => (m.type === "transfer" ? m.quantity : m.delta) },
          { header: "Before", value: (m) => m.stock_before }, { header: "After", value: (m) => m.stock_after },
          { header: "From", value: (m) => m.from_location }, { header: "To", value: (m) => m.to_location }, { header: "User", value: (m) => m.user_name },
          { header: "Reason / notes", value: (m) => [m.reason, m.notes].filter(Boolean).join(" — ") },
        ]} />
    </>}>
      {isLoading || !data ? <PageLoader /> : !data.rows.length ? <EmptyState title="No movements in this period" /> : (
        <>
          <p className="mb-2 text-sm text-slate-500">{data.count} movements (showing latest 100 — export for all)</p>
          <MovementTable rows={data.rows} />
        </>
      )}
    </Card>
  );
}

interface TopRow { product_id: string; name: string; sku: string | null; barcode: string | null; removed: number; movements: number; current_stock: number; minimum_stock: number }

function ActivityReport() {
  const { settings } = useAuth();
  const [days, setDays] = useState<1 | 7 | 30>(7);
  const since = useMemo(() => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - (days - 1)); return d.toISOString(); }, [days]);
  const { data = [], isLoading } = useQuery({
    queryKey: ["reports", "top", since],
    queryFn: async () => {
      const { data, error } = await getSupabase().rpc("report_top_removed", { p_since: since, p_limit: 50 });
      if (error) throw toAppError(error);
      return data as TopRow[];
    },
  });
  const max = Math.max(1, ...data.map((r) => Number(r.removed)));
  return (
    <Card title="Most removed products" actions={<>
      <div className="flex rounded-lg bg-slate-100 p-0.5 text-sm font-semibold">
        {([1, 7, 30] as const).map((d) => <button key={d} onClick={() => setDays(d)} className={clsx("rounded-md px-3 py-1", days === d && "bg-white shadow")}>{d === 1 ? "Today" : `${d} days`}</button>)}
      </div>
      <ExportMenu<TopRow> name="product-activity" title={`Most removed products — ${days === 1 ? "today" : `last ${days} days`}`} subtitle={settings?.company_name} load={async () => data}
        columns={[{ header: "Product", value: (r) => r.name, width: 30 }, { header: "SKU", value: (r) => r.sku }, { header: "Units removed", value: (r) => Number(r.removed) },
          { header: "Removals", value: (r) => Number(r.movements) }, { header: "Current stock", value: (r) => r.current_stock }, { header: "Minimum", value: (r) => r.minimum_stock }]} />
    </>}>
      {isLoading ? <PageLoader /> : !data.length ? <EmptyState title="No removals in this period" /> : (
        <ul className="space-y-2.5">
          {data.map((r, i) => (
            <li key={r.product_id}>
              <Link href={`/products/${r.product_id}`} className="block">
                <div className="flex items-baseline justify-between gap-3 text-sm">
                  <span className="truncate font-medium" dir="auto"><span className="mr-2 text-slate-400">{i + 1}.</span>{r.name}</span>
                  <span className="shrink-0 tabular"><b>{fmtInt(Number(r.removed))}</b> <span className="text-slate-400">units · {r.movements}×</span></span>
                </div>
                <div className="mt-1 h-2 rounded-full bg-slate-100"><div className="h-2 rounded-full bg-brand-600" style={{ width: `${(Number(r.removed) / max) * 100}%` }} /></div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

function ValueReport() {
  const { settings } = useAuth();
  const cur = settings?.currency ?? "USD";
  const { data: s } = useDashboard();
  const { data = [], isLoading } = useAll();
  const byCat = useMemo(() => {
    const m = new Map<string, { units: number; value: number; count: number }>();
    data.forEach((p) => {
      const k = p.category_name ?? "Uncategorised";
      const e = m.get(k) ?? { units: 0, value: 0, count: 0 };
      e.units += p.current_stock; e.value += Number(p.stock_value); e.count++;
      m.set(k, e);
    });
    return [...m.entries()].sort((a, b) => b[1].value - a[1].value);
  }, [data]);
  const top = [...data].sort((a, b) => Number(b.stock_value) - Number(a.stock_value)).slice(0, 15);
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">
        <Stat label="Total inventory value" value={s ? fmtMoney(s.inventory_value, cur) : "…"} tone="blue" />
        <Stat label="Priced products" value={s ? `${s.priced_products} / ${s.products}` : "…"} />
        <Stat label="Total units" value={s ? fmtInt(s.total_items) : "…"} />
      </div>
      {s && s.priced_products < s.products && <p className="text-sm text-amber-700">{s.products - s.priced_products} products have no purchase price and count as 0.</p>}
      <Card title="Value by category" actions={<ExportMenu name="inventory-value" title="Inventory Value Report" subtitle={settings?.company_name}
        summary={s ? [["Total value", fmtMoney(s.inventory_value, cur)], ["Units", fmtInt(s.total_items)]] : []}
        columns={productCols(cur)} load={async () => [...data].sort((a, b) => Number(b.stock_value) - Number(a.stock_value))} />}>
        {isLoading ? <PageLoader /> : (
          <table className="w-full text-sm">
            <thead className="text-left text-xs font-semibold uppercase text-slate-500"><tr className="border-b"><th className="py-2">Category</th><th className="py-2 text-right">Products</th><th className="py-2 text-right">Units</th><th className="py-2 text-right">Value</th></tr></thead>
            <tbody className="divide-y divide-slate-100">
              {byCat.map(([k, v]) => <tr key={k}><td className="py-2">{k}</td><td className="py-2 text-right tabular">{v.count}</td><td className="py-2 text-right tabular">{fmtInt(v.units)}</td><td className="py-2 text-right font-semibold tabular">{fmtMoney(v.value, cur)}</td></tr>)}
            </tbody>
          </table>
        )}
      </Card>
      <Card title="Highest value products">{isLoading ? <PageLoader /> : <ProductTable rows={top} showValue={cur} />}</Card>
    </div>
  );
}
