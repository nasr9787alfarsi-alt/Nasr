"use client";
import clsx from "clsx";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Camera, Package, Plus, ScanLine, Search } from "lucide-react";
import { ExportMenu } from "@/components/ExportMenu";
import { LocationSelect } from "@/components/LocationSelect";
import { ProductImage } from "@/components/ProductImage";
import { EmptyState, ErrorBox, Input, LinkButton, PageHeader, Select, Spinner, StatusBadge } from "@/components/ui";
import { useAuth, useCanCreateProducts } from "@/lib/auth";
import { searchAllProducts, useCategories, useProducts } from "@/lib/queries";
import { STATUS_LABEL, fmtMoney } from "@/lib/format";
import type { Product } from "@/lib/types";

const PAGE = 50;

export default function ProductsPage() {
  const canCreate = useCanCreateProducts();
  const { settings } = useAuth();
  const [q, setQ] = useState("");
  const [debounced, setDebounced] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [categoryId, setCategoryId] = useState<string | null>(null);
  const [locationId, setLocationId] = useState<string | null>(null);
  const [archived, setArchived] = useState(false);
  const [page, setPage] = useState(0);
  const { data: categories = [] } = useCategories();

  useEffect(() => { const t = setTimeout(() => { setDebounced(q); setPage(0); }, 200); return () => clearTimeout(t); }, [q]);
  useEffect(() => {
    const sp = new URLSearchParams(window.location.search);
    if (sp.get("status")) setStatus(sp.get("status"));
    if (sp.get("location")) setLocationId(sp.get("location"));
  }, []);
  const filters = { q: debounced, status, categoryId, locationId, includeArchived: archived };
  const { data = [], isLoading, isFetching, error, refetch } = useProducts({ ...filters, limit: PAGE + 1, offset: page * PAGE });
  const rows = data.slice(0, PAGE);
  const hasMore = data.length > PAGE;

  return (
    <div>
      <PageHeader title="Products" subtitle="Search by name, SKU, barcode, category or location"
        actions={<>
          <ExportMenu<Product> name="products" title="Inventory Report" subtitle={settings?.company_name}
            load={() => searchAllProducts(filters)}
            columns={[
              { header: "Name", value: (p) => p.name, width: 32 }, { header: "SKU", value: (p) => p.sku }, { header: "Barcode", value: (p) => p.barcode, width: 16 },
              { header: "Category", value: (p) => p.category_name }, { header: "Location", value: (p) => p.location_path, width: 28 },
              { header: "Stock", value: (p) => p.current_stock, width: 8 }, { header: "Minimum", value: (p) => p.minimum_stock, width: 8 },
              { header: "Status", value: (p) => STATUS_LABEL[p.status] }, { header: "Unit", value: (p) => p.unit, width: 6 },
              { header: "Purchase price", value: (p) => p.purchase_price }, { header: "Stock value", value: (p) => Number(p.stock_value) },
            ]} />
          {canCreate && <LinkButton href="/products/new" variant="primary" icon={<Plus className="size-4" />}>Add product</LinkButton>}
        </>} />

      <div className="mb-4 space-y-3">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 size-5 -translate-y-1/2 text-slate-400" />
          <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search name, barcode, part number, SKU, category, location…" className="h-12 pl-10 pr-24" type="search" />
          <div className="absolute right-2 top-1/2 flex -translate-y-1/2 gap-0.5">
            <Link href="/visual-search" className="rounded-lg p-2 text-brand-600 hover:bg-brand-50" aria-label="Search by photo" title="Search by photo"><Camera className="size-5" /></Link>
            <Link href="/scan" className="rounded-lg p-2 text-brand-600 hover:bg-brand-50" aria-label="Scan"><ScanLine className="size-5" /></Link>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {[null, "in_stock", "low_stock", "critical_stock", "out_of_stock", "expiring"].map((s) => (
            <button key={s ?? "all"} onClick={() => { setStatus(s); setPage(0); }}
              className={clsx("rounded-full px-3 py-1.5 text-sm font-semibold ring-1 ring-inset",
                status === s ? "bg-slate-900 text-white ring-slate-900" : "bg-white text-slate-700 ring-slate-300")}>
              {s === "expiring" ? "Expiring soon" : s ? STATUS_LABEL[s as keyof typeof STATUS_LABEL] : "All"}
            </button>
          ))}
          <Select value={categoryId ?? ""} onChange={(e) => { setCategoryId(e.target.value || null); setPage(0); }} className="h-9 w-auto min-w-36 text-sm">
            <option value="">All categories</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select>
          <div className="w-auto min-w-44 [&_select]:h-9 [&_select]:text-sm">
            <LocationSelect value={locationId} onChange={(v) => { setLocationId(v); setPage(0); }} emptyLabel="All locations" />
          </div>
          <label className="flex items-center gap-2 text-sm text-slate-600"><input type="checkbox" checked={archived} onChange={(e) => setArchived(e.target.checked)} /> Show archived</label>
          {isFetching && <Spinner className="size-4" />}
        </div>
      </div>

      {error ? <ErrorBox error={error} onRetry={() => refetch()} /> : isLoading ? (
        <div className="flex justify-center py-12"><Spinner /></div>
      ) : rows.length === 0 ? (
        <EmptyState icon={<Package className="size-12" />} title={debounced || status ? "No matching products" : "No products yet"}
          text={debounced || status ? "Try a different search or filter." : "Scan a barcode or add your first product."}
          action={canCreate && !debounced ? <LinkButton href="/scan" variant="primary" icon={<ScanLine className="size-4" />}>Scan a barcode</LinkButton> : undefined} />
      ) : (
        <>
          {/* Mobile cards */}
          <ul className="space-y-2 md:hidden">
            {rows.map((p) => (
              <li key={p.id}>
                <Link href={`/products/${p.id}`} className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white p-3 active:bg-slate-50">
                  <ProductImage src={p.image_url} alt={p.name} className="size-14 shrink-0" />
                  <div className="min-w-0 flex-1">
                    <div className="truncate font-semibold" dir="auto">{p.name}</div>
                    <div className="truncate font-mono text-xs text-slate-500">{p.barcode ?? p.sku ?? "—"}</div>
                    <div className="mt-1 flex items-center gap-2"><StatusBadge status={p.status} /><span className="truncate text-xs text-slate-500">{p.location_label}</span></div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold tabular">{p.current_stock}</div>
                    <div className="text-[11px] text-slate-400">min {p.minimum_stock}</div>
                  </div>
                </Link>
              </li>
            ))}
          </ul>

          {/* Desktop table */}
          <div className="hidden overflow-hidden rounded-2xl border border-slate-200 bg-white md:block">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3">Product</th><th className="px-3 py-3">SKU</th><th className="px-3 py-3">Barcode</th>
                  <th className="px-3 py-3">Category</th><th className="px-3 py-3 text-right">Stock</th><th className="px-3 py-3 text-right">Min</th>
                  <th className="px-3 py-3">Location</th><th className="px-3 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((p) => (
                  <tr key={p.id} className={clsx("hover:bg-slate-50", !p.active && "opacity-60")}>
                    <td className="px-4 py-2.5">
                      <Link href={`/products/${p.id}`} className="flex items-center gap-3">
                        <ProductImage src={p.image_url} alt={p.name} className="size-10 shrink-0" />
                        <span className="font-semibold text-slate-900 hover:text-brand-700" dir="auto">{p.name}{!p.active && " (archived)"}</span>
                      </Link>
                    </td>
                    <td className="px-3 py-2.5 font-mono text-xs">{p.sku ?? "—"}</td>
                    <td className="px-3 py-2.5 font-mono text-xs">{p.barcode ?? "—"}</td>
                    <td className="px-3 py-2.5">{p.category_name ?? "—"}</td>
                    <td className="px-3 py-2.5 text-right text-base font-bold tabular">{p.current_stock}</td>
                    <td className="px-3 py-2.5 text-right tabular text-slate-500">{p.minimum_stock}</td>
                    <td className="px-3 py-2.5 text-slate-600">{p.location_label ?? "—"}</td>
                    <td className="px-3 py-2.5"><StatusBadge status={p.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="mt-4 flex items-center justify-between text-sm text-slate-500">
            <span>Page {page + 1}{settings && rows.length > 0 && ` · value on page ${fmtMoney(rows.reduce((s, p) => s + Number(p.stock_value), 0), settings.currency)}`}</span>
            <div className="flex gap-2">
              <button disabled={page === 0} onClick={() => setPage((p) => p - 1)} className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 font-semibold disabled:opacity-40">Previous</button>
              <button disabled={!hasMore} onClick={() => setPage((p) => p + 1)} className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 font-semibold disabled:opacity-40">Next</button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
