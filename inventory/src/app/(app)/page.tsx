"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle, BarChart3, Boxes, CalendarClock, Minus, PackageCheck, PackagePlus, PackageX, ScanLine, ShieldAlert, Zap,
} from "lucide-react";
import { MovementTable } from "@/components/MovementTable";
import { LocationSelect } from "@/components/LocationSelect";
import { CategoryStatusBars, MovementChart, StatusBar, TopBars } from "@/components/charts";
import { Card, EmptyState, PageLoader, Select, Stat, StatusBadge } from "@/components/ui";
import { useAuth, useCanCreateProducts } from "@/lib/auth";
import { fmtInt, fmtMoney } from "@/lib/format";
import { getSupabase } from "@/lib/supabase/client";
import { useCategories, useDashboardStats, useLowStock, useMovements, useRecommendations } from "@/lib/queries";

export default function Dashboard() {
  const { profile, allowed, settings } = useAuth();
  const canCreate = useCanCreateProducts();
  const [locationId, setLocationId] = useState<string | null>(null);
  const [categoryId, setCategoryId] = useState<string | null>(null);
  const [days, setDays] = useState(30);
  const { data: categories = [] } = useCategories();
  const { data: s } = useDashboardStats({ locationId, categoryId, days });
  const canRestock = allowed("restock.manage") || allowed("reports.view");
  const { data: recs } = useRecommendations(canRestock);
  const { data: low = [] } = useLowStock(8);
  const { data: recent } = useMovements({ limit: 8 });
  const filtered = !!(locationId || categoryId);

  // Raise expiry notifications (idempotent, cheap).
  useEffect(() => { getSupabase().rpc("expiry_scan").then(() => {}); }, []);

  const attention = (s?.low_stock ?? 0) + (s?.critical_stock ?? 0) + (s?.out_of_stock ?? 0);
  const restockList = canRestock ? (recs ?? []).slice(0, 8) : [];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-sm text-slate-500">Hello, {profile?.name?.split(" ")[0] || "there"}</p>
          <h1 className="text-2xl font-bold tracking-tight">Inventory dashboard</h1>
        </div>
        {/* Filters: one row, above everything they affect */}
        <div className="flex flex-wrap items-center gap-2 [&_select]:h-9 [&_select]:text-sm">
          <div className="w-48"><LocationSelect value={locationId} onChange={setLocationId} emptyLabel="All locations" /></div>
          <div className="w-40"><Select value={categoryId ?? ""} onChange={(e) => setCategoryId(e.target.value || null)} aria-label="Category">
            <option value="">All categories</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select></div>
          <div className="w-36"><Select value={days} onChange={(e) => setDays(Number(e.target.value))} aria-label="Period">
            <option value={7}>Last 7 days</option><option value={30}>Last 30 days</option><option value={90}>Last 90 days</option>
          </Select></div>
        </div>
      </div>

      <Link href="/scan" className="flex h-24 items-center justify-center gap-3 rounded-3xl bg-brand-600 text-2xl font-bold text-white shadow-lg active:bg-brand-700 md:hidden">
        <ScanLine className="size-9" /> SCAN BARCODE
      </Link>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <Stat label="Products" value={s ? fmtInt(s.products) : "…"} icon={<Boxes className="size-4" />} href="/products" />
        <Stat label="Total quantity" value={s ? fmtInt(s.total_quantity) : "…"} icon={<PackageCheck className="size-4" />} tone="blue" />
        <Stat label="Low stock" value={s ? fmtInt(s.low_stock) : "…"} tone="amber" icon={<AlertTriangle className="size-4" />} href="/products?status=low_stock" />
        <Stat label="Critical" value={s ? fmtInt(s.critical_stock) : "…"} tone="red" icon={<ShieldAlert className="size-4" />} href="/products?status=critical_stock" />
        <Stat label="Out of stock" value={s ? fmtInt(s.out_of_stock) : "…"} icon={<PackageX className="size-4" />} href="/products?status=out_of_stock" />
        <Stat label="Expiring soon" value={s ? fmtInt(s.expiring_soon) : "…"} tone={s?.expiring_soon ? "red" : "slate"} icon={<CalendarClock className="size-4" />} href="/products?status=expiring" />
      </div>

      {attention > 0 && !filtered && (
        <Link href="/alerts" className="flex items-center gap-3 rounded-2xl border-2 border-amber-300 bg-amber-50 p-4">
          <AlertTriangle className="size-7 shrink-0 text-amber-600" />
          <div>
            <div className="font-bold uppercase tracking-wide text-amber-900">Needs attention</div>
            <div className="text-sm text-amber-800">
              {s?.critical_stock ? `${s.critical_stock} critical · ` : ""}{s?.out_of_stock ? `${s.out_of_stock} out of stock · ` : ""}{s?.low_stock ?? 0} low
            </div>
          </div>
        </Link>
      )}

      <Card title="Stock health">
        {!s ? <PageLoader /> : <StatusBar counts={{ healthy: s.healthy, low: s.low_stock, critical: s.critical_stock, out: s.out_of_stock }} />}
      </Card>

      <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <Card title={`Units in & out — last ${days} days`}>
          {!s ? <PageLoader /> : (
            <>
              <MovementChart series={s.series} />
              <div className="mt-3 grid grid-cols-3 gap-2 border-t border-slate-100 pt-3 text-center text-sm">
                <div><div className="text-lg font-bold tabular">{fmtInt(s.period_movements)}</div><div className="text-xs text-slate-500">movements</div></div>
                <div><div className="text-lg font-bold tabular">+{fmtInt(s.period_added)}</div><div className="text-xs text-slate-500">units added</div></div>
                <div><div className="text-lg font-bold tabular">−{fmtInt(s.period_removed)}</div><div className="text-xs text-slate-500">units removed</div></div>
              </div>
              {s.movements_by_source?.excel ? <p className="mt-2 text-xs text-slate-500">{fmtInt(s.movements_by_source.excel)} of these movements came from Excel.</p> : null}
            </>
          )}
        </Card>
        <Card title={`Most used products — ${days} days`}>
          {!s ? <PageLoader /> : <TopBars rows={s.top_used.map((t) => ({ id: t.id, name: t.name, value: Number(t.removed), unit: t.unit }))} />}
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card title={canRestock ? "Restock recommendations" : "Needs restocking"}
          actions={<Link href={canRestock ? "/restock?tab=recommendations" : "/alerts"} className="text-sm font-semibold text-brand-600">View all</Link>} padded={false}>
          {canRestock ? (
            !recs ? <PageLoader /> : restockList.length === 0 ? <EmptyState title="All good" text="Nothing needs to be ordered." /> : (
              <ul className="divide-y divide-slate-100">
                {restockList.map((r) => (
                  <li key={r.product_id}>
                    <Link href={`/products/${r.product_id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50">
                      <div className="min-w-0 flex-1">
                        <div className="truncate font-semibold" dir="auto">{r.name}</div>
                        <div className="text-xs text-slate-500">
                          {r.current_stock} in stock{r.days_left !== null ? ` · ~${Math.round(r.days_left)} days left` : ""}{r.on_order ? ` · ${r.on_order} on order` : ""}
                        </div>
                      </div>
                      <div className="text-right text-sm"><span className="text-xs text-slate-500">order</span><div className="text-lg font-bold tabular">{fmtInt(r.recommended)}</div></div>
                      <StatusBadge status={r.status} className="hidden sm:inline-flex" />
                    </Link>
                  </li>
                ))}
              </ul>
            )
          ) : low.length === 0 ? <EmptyState title="All good" text="No products are low or out of stock." /> : (
            <ul className="divide-y divide-slate-100">
              {low.map((p) => (
                <li key={p.id}>
                  <Link href={`/products/${p.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50">
                    <div className="min-w-0 flex-1"><div className="truncate font-semibold" dir="auto">{p.name}</div><div className="text-xs text-slate-500">{p.location_label ?? "Unassigned"}</div></div>
                    <div className="text-right text-sm tabular"><b className="text-lg">{p.current_stock}</b><span className="text-slate-400"> / {p.minimum_stock}</span></div>
                    <StatusBadge status={p.status} />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card title="Status by category">
          {!s ? <PageLoader /> : <CategoryStatusBars rows={s.by_category.map((c) => ({ ...c, healthy: Number(c.healthy), low: Number(c.low), critical: Number(c.critical), out: Number(c.out) }))} />}
          {allowed("reports.view") && s && (
            <div className="mt-3 rounded-xl bg-slate-50 p-3 text-sm">
              <div className="text-slate-500">Inventory value (purchase price){filtered ? " — filtered" : ""}</div>
              <div className="text-xl font-bold tabular">{fmtMoney(s.inventory_value, settings?.currency)}</div>
            </div>
          )}
        </Card>
      </div>

      <Card title="Quick actions">
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-6">
          <QA href="/scan" icon={<ScanLine />} label="Scan" tone="bg-brand-600 text-white" />
          <QA href="/scan/quick" icon={<Zap />} label="Quick Scan" tone="bg-amber-500 text-white" />
          {canCreate && <QA href="/products/new" icon={<PackagePlus />} label="Add Product" />}
          <QA href="/scan?action=add" icon={<PackageCheck />} label="Receive Stock" />
          <QA href="/scan?action=remove" icon={<Minus />} label="Remove Stock" />
          {allowed("reports.view") && <QA href="/reports" icon={<BarChart3 />} label="Reports" />}
        </div>
      </Card>

      <Card title="Recent movements" actions={<Link href="/movements" className="text-sm font-semibold text-brand-600">View all</Link>}>
        {!recent ? <PageLoader /> : recent.rows.length === 0 ? <EmptyState title="No movements yet" text="Scan a product and add or remove stock to see activity here." /> : <MovementTable rows={recent.rows} />}
      </Card>
    </div>
  );
}

function QA({ href, icon, label, tone = "bg-slate-100 text-slate-700" }: { href: string; icon: React.ReactNode; label: string; tone?: string }) {
  return (
    <Link href={href} className="flex flex-col items-center gap-2 rounded-2xl p-2 text-center text-xs font-semibold text-slate-700 active:bg-slate-50">
      <span className={`flex size-14 items-center justify-center rounded-2xl [&>svg]:size-7 ${tone}`}>{icon}</span>{label}
    </Link>
  );
}
