"use client";
import Link from "next/link";
import { ClipboardList, Minus, Plus, Repeat2, SlidersHorizontal } from "lucide-react";
import { useAuth } from "@/lib/auth";
import { useStockLevels } from "@/lib/queries";
import { useStoreTotals } from "./StoreStock";
import { FORMAT_LABELS } from "@/lib/barcode";
import type { Product } from "@/lib/types";
import { ProductImage } from "./ProductImage";
import { StatusBadge } from "./ui";
import type { StockAction } from "./StockActionSheet";

export function ProductScanCard({ product, onAction, fromCache }: { product: Product; onAction: (a: StockAction) => void; fromCache?: boolean }) {
  const { allowed } = useAuth();
  const { data: levels } = useStockLevels(product.id);
  const { rows, activeQty, active } = useStoreTotals(levels ?? []);
  const others = rows.filter((r) => !r.active);
  return (
    <div className="rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div className="flex gap-4 p-4">
        <ProductImage src={product.image_url} alt={product.name} className="size-20 shrink-0" />
        <div className="min-w-0 flex-1">
          <div className="flex items-start justify-between gap-2">
            <h2 className="text-lg font-bold leading-tight" dir="auto">{product.name}</h2>
            {product.status && <StatusBadge status={product.status} />}
          </div>
          {!product.active && <span className="mt-1 inline-block rounded bg-slate-200 px-1.5 text-xs font-semibold">ARCHIVED</span>}
          {fromCache && <p className="mt-1 text-xs font-semibold text-amber-700">Offline — stock shown may be out of date</p>}
        </div>
      </div>
      <dl className="grid grid-cols-2 gap-px border-y border-slate-100 bg-slate-100 text-sm">
        <Cell label={active && levels ? `In ${active.name}` : "Current stock"} value={<span className="text-2xl font-bold tabular">{active && levels ? activeQty : product.current_stock} <span className="text-sm font-medium text-slate-500">{product.unit}</span></span>} />
        <Cell label="Minimum stock" value={<span className="text-2xl font-bold tabular text-slate-600">{product.minimum_stock}</span>} />
        <Cell label="Barcode" value={<span className="font-mono">{product.barcode ?? "—"}{product.barcode_format && <span className="block font-sans text-xs text-slate-400">{FORMAT_LABELS[product.barcode_format] ?? product.barcode_format}</span>}</span>} />
        <Cell label="SKU" value={<span className="font-mono">{product.sku ?? "—"}</span>} />
        {active && levels ? (
          <Cell label="Other stores" wide value={others.length ? others.map((r) => `${r.name}: ${r.qty}`).join(" · ") : <span className="text-slate-400">None</span>} />
        ) : <Cell label="Location" value={product.location_label ?? "Unassigned"} wide />}
      </dl>
      <div className="grid grid-cols-2 gap-3 p-4">
        <button onClick={() => onAction("add")} className="flex h-16 items-center justify-center gap-2 rounded-2xl bg-emerald-600 text-lg font-bold text-white active:bg-emerald-700">
          <Plus className="size-6" /> ADD STOCK
        </button>
        <button onClick={() => onAction("remove")} className="flex h-16 items-center justify-center gap-2 rounded-2xl bg-red-600 text-lg font-bold text-white active:bg-red-700">
          <Minus className="size-6" /> REMOVE
        </button>
        {allowed("stock.transfer") && (
          <button onClick={() => onAction("transfer")} className="flex h-14 items-center justify-center gap-2 rounded-2xl border border-slate-300 bg-white font-bold text-slate-800 active:bg-slate-50">
            <Repeat2 className="size-5" /> TRANSFER
          </button>
        )}
        <Link href={`/products/${product.id}`} className="flex h-14 items-center justify-center gap-2 rounded-2xl border border-slate-300 bg-white font-bold text-slate-800 active:bg-slate-50">
          <ClipboardList className="size-5" /> VIEW DETAILS
        </Link>
        {allowed("stock.adjust") && (
          <button onClick={() => onAction("adjust")} className="col-span-2 flex h-12 items-center justify-center gap-2 rounded-2xl border border-dashed border-slate-300 text-sm font-semibold text-slate-600 active:bg-slate-50">
            <SlidersHorizontal className="size-4" /> Stock adjustment
          </button>
        )}
      </div>
    </div>
  );
}

function Cell({ label, value, wide }: { label: string; value: React.ReactNode; wide?: boolean }) {
  return (
    <div className={`bg-white px-4 py-3 ${wide ? "col-span-2" : ""}`}>
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</dt>
      <dd className="mt-0.5 font-medium text-slate-900" dir="auto">{value}</dd>
    </div>
  );
}
