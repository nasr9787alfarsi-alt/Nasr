"use client";
import Link from "next/link";
import { AlertTriangle, BarChart3, Boxes, Minus, PackageCheck, PackagePlus, PackageX, ScanLine, Zap } from "lucide-react";
import { MovementTable } from "@/components/MovementTable";
import { Card, EmptyState, PageLoader, Stat, StatusBadge } from "@/components/ui";
import { useAuth, useCanCreateProducts } from "@/lib/auth";
import { fmtInt, fmtMoney } from "@/lib/format";
import { useDashboard, useLowStock, useMovements } from "@/lib/queries";

export default function Dashboard() {
  const { profile, can, settings } = useAuth();
  const canCreate = useCanCreateProducts();
  const { data: s } = useDashboard();
  const { data: low = [] } = useLowStock(8);
  const { data: recent } = useMovements({ limit: 8 });
  const needing = (s?.low_stock ?? 0) + (s?.out_of_stock ?? 0);

  return (
    <div className="space-y-5">
      <div>
        <p className="text-sm text-slate-500">Hello, {profile?.name?.split(" ")[0] || "there"}</p>
        <h1 className="text-2xl font-bold tracking-tight">Inventory dashboard</h1>
      </div>

      {/* Mobile: the scan button is the hero */}
      <Link href="/scan" className="flex h-24 items-center justify-center gap-3 rounded-3xl bg-brand-600 text-2xl font-bold text-white shadow-lg active:bg-brand-700 md:hidden">
        <ScanLine className="size-9" /> SCAN BARCODE
      </Link>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label="Products" value={s ? fmtInt(s.products) : "…"} icon={<Boxes className="size-4" />} href="/products" />
        <Stat label="Total items" value={s ? fmtInt(s.total_items) : "…"} icon={<PackageCheck className="size-4" />} tone="blue" />
        <Stat label="Low stock" value={s ? fmtInt(s.low_stock) : "…"} tone="amber" icon={<AlertTriangle className="size-4" />} href="/products?status=low_stock" />
        <Stat label="Out of stock" value={s ? fmtInt(s.out_of_stock) : "…"} tone="red" icon={<PackageX className="size-4" />} href="/products?status=out_of_stock" />
      </div>

      {needing > 0 && (
        <Link href="/alerts" className="flex items-center gap-3 rounded-2xl border-2 border-amber-300 bg-amber-50 p-4">
          <AlertTriangle className="size-7 shrink-0 text-amber-600" />
          <div>
            <div className="font-bold uppercase tracking-wide text-amber-900">Low stock</div>
            <div className="text-sm text-amber-800">{needing} product{needing > 1 ? "s need" : " needs"} restocking</div>
          </div>
        </Link>
      )}

      <Card title="Quick actions">
        <div className="grid grid-cols-3 gap-3 sm:grid-cols-6">
          <QA href="/scan" icon={<ScanLine />} label="Scan" tone="bg-brand-600 text-white" />
          <QA href="/scan/quick" icon={<Zap />} label="Quick Scan" tone="bg-amber-500 text-white" />
          {canCreate && <QA href="/products/new" icon={<PackagePlus />} label="Add Product" />}
          <QA href="/scan?action=add" icon={<PackageCheck />} label="Receive Stock" />
          <QA href="/scan?action=remove" icon={<Minus />} label="Remove Stock" />
          {can("manager") && <QA href="/reports" icon={<BarChart3 />} label="Reports" />}
        </div>
      </Card>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Needs restocking" actions={<Link href="/alerts" className="text-sm font-semibold text-brand-600">View all</Link>} padded={false}>
          {low.length === 0 ? <EmptyState title="All good" text="No products are low or out of stock." /> : (
            <ul className="divide-y divide-slate-100">
              {low.map((p) => (
                <li key={p.id}>
                  <Link href={`/products/${p.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50">
                    <div className="min-w-0 flex-1">
                      <div className="truncate font-semibold" dir="auto">{p.name}</div>
                      <div className="text-xs text-slate-500">{p.location_label ?? "Unassigned"}</div>
                    </div>
                    <div className="text-right text-sm tabular"><b className="text-lg">{p.current_stock}</b><span className="text-slate-400"> / {p.minimum_stock}</span></div>
                    <StatusBadge status={p.status} />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card title="Today" padded>
          {!s ? <PageLoader /> : (
            <div className="grid grid-cols-3 gap-3 text-center">
              <div><div className="text-2xl font-bold tabular">{fmtInt(s.movements_today)}</div><div className="text-xs text-slate-500">movements</div></div>
              <div><div className="text-2xl font-bold tabular text-emerald-600">+{fmtInt(s.added_today)}</div><div className="text-xs text-slate-500">units in</div></div>
              <div><div className="text-2xl font-bold tabular text-red-600">−{fmtInt(s.removed_today)}</div><div className="text-xs text-slate-500">units out</div></div>
            </div>
          )}
          {can("manager") && s && (
            <div className="mt-4 rounded-xl bg-slate-50 p-3 text-sm">
              <div className="text-slate-500">Inventory value (purchase price)</div>
              <div className="text-xl font-bold tabular">{fmtMoney(s.inventory_value, settings?.currency)}</div>
              {s.priced_products < s.products && <div className="text-xs text-slate-400">{s.products - s.priced_products} products have no purchase price</div>}
            </div>
          )}
        </Card>
      </div>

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
