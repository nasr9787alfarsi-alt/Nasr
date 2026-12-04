"use client";
import Link from "next/link";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { toast } from "sonner";
import { AlertTriangle, ArchiveRestore, Barcode, ChevronLeft, Minus, Pencil, Plus, Repeat2, SlidersHorizontal, Tag, Trash2, Truck } from "lucide-react";
import { MovementTable } from "@/components/MovementTable";
import { ProductImage } from "@/components/ProductImage";
import { StockActionSheet, type StockAction } from "@/components/StockActionSheet";
import { Button, Card, EmptyState, ErrorBox, LinkButton, PageLoader, StatusBadge } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { FORMAT_LABELS } from "@/lib/barcode";
import { fmtDateTime, fmtMoney } from "@/lib/format";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";
import { useInvalidateStock, useMovements, useProduct, useStockLevels } from "@/lib/queries";

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const { can, allowed, settings } = useAuth();
  const invalidate = useInvalidateStock();
  const { data: p, isLoading, error, refetch } = useProduct(id);
  const { data: levels = [] } = useStockLevels(id);
  const [page, setPage] = useState(0);
  const { data: hist } = useMovements({ productId: id, limit: 25, offset: page * 25 });
  const [action, setAction] = useState<StockAction | null>(null);

  if (isLoading) return <PageLoader />;
  if (error || !p) return <ErrorBox error={error ?? { message: "Product not found" }} onRetry={() => refetch()} />;

  const currency = settings?.currency ?? "USD";
  const needsRestock = p.status !== "in_stock" && p.active;

  async function remove() {
    if (!confirm(`Delete "${p!.name}"? Products with history are archived instead (history is kept).`)) return;
    const { data, error } = await getSupabase().rpc("product_delete", { p_product_id: p!.id });
    if (error) return toast.error(errorMessage(error));
    invalidate();
    if (data === "deleted") { toast.success("Product deleted"); router.replace("/products"); }
    else toast.success("Product archived (it has stock history)");
  }
  async function restoreProduct() {
    const { error } = await getSupabase().from("products").update({ active: true }).eq("id", p!.id);
    if (error) return toast.error(errorMessage(error));
    invalidate(); toast.success("Product restored");
  }
  async function assignBarcode() {
    const { data, error } = await getSupabase().rpc("product_assign_internal_barcode", { p_product_id: p!.id });
    if (error) return toast.error(toAppError(error).message);
    invalidate(); toast.success(`Internal barcode ${data} assigned`);
  }

  return (
    <div className="space-y-4">
      <Link href="/products" className="inline-flex items-center gap-1 text-sm font-medium text-slate-500 hover:text-slate-800"><ChevronLeft className="size-4" />Products</Link>

      {needsRestock && (
        <div className="flex flex-wrap items-center gap-3 rounded-2xl border-2 border-amber-300 bg-amber-50 p-4">
          <AlertTriangle className="size-6 text-amber-600" />
          <div className="flex-1">
            <div className="font-bold text-amber-900">Restock required</div>
            <div className="text-sm text-amber-800">Current: {p.current_stock} · Minimum: {p.minimum_stock}{p.critical_stock > 0 && ` · Critical: ${p.critical_stock}`}</div>
          </div>
          {allowed("restock.manage") && <LinkButton href={`/restock/new?product=${p.id}`} variant="warning" icon={<Truck className="size-4" />}>CREATE RESTOCK</LinkButton>}
        </div>
      )}

      <div className="grid gap-4 lg:grid-cols-[1fr_340px]">
        <Card>
          <div className="flex flex-col gap-5 sm:flex-row">
            <ProductImage src={p.image_url} alt={p.name} className="aspect-square w-full shrink-0 sm:size-44" />
            <div className="min-w-0 flex-1 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <h1 className="text-2xl font-bold leading-tight" dir="auto">{p.name}</h1>
                <StatusBadge status={p.status} />
              </div>
              {!p.active && <div className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-semibold">Archived product</div>}
              <dl className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
                <Info label="Barcode" value={p.barcode ? <span className="font-mono">{p.barcode}</span> : "—"}
                  sub={p.barcode ? `${FORMAT_LABELS[p.barcode_format ?? ""] ?? "Unknown type"}${p.barcode_source === "internal" ? " · internal" : ""}` : undefined} />
                <Info label="SKU" value={<span className="font-mono">{p.sku ?? "—"}</span>} />
                <Info label="Part number" value={<span className="font-mono">{p.part_number ?? "—"}</span>} />
                <Info label="Current stock" value={<span className="text-3xl font-bold tabular">{p.current_stock}</span>} sub={p.unit} />
                <Info label="Minimum / critical" value={<span className="text-3xl font-bold tabular text-slate-500">{p.minimum_stock}<span className="text-xl text-red-400"> / {p.critical_stock}</span></span>} />
                {p.expiry_date && <Info label="Expiry date" value={<span className={p.days_to_expiry !== null && p.days_to_expiry <= (settings?.expiry_warning_days ?? 30) ? "font-bold text-red-700" : ""}>{p.expiry_date}</span>}
                  sub={p.days_to_expiry === null ? undefined : p.days_to_expiry < 0 ? "Expired" : `${p.days_to_expiry} days left`} />}
                <Info label="Location" value={p.location_label ?? "Unassigned"} />
                <Info label="Category" value={p.category_name ?? "—"} />
                <Info label="Supplier" value={p.supplier_name ?? "—"} />
                {can("manager") && <Info label="Purchase / selling" value={`${fmtMoney(p.purchase_price, currency)} / ${fmtMoney(p.selling_price, currency)}`} />}
              </dl>
              {p.notes && <p className="rounded-lg bg-slate-50 p-3 text-sm text-slate-700" dir="auto">{p.notes}</p>}
            </div>
          </div>
        </Card>

        <div className="space-y-4">
          <Card title="Actions">
            <div className="grid grid-cols-2 gap-2">
              <Button variant="success" size="lg" icon={<Plus className="size-5" />} onClick={() => setAction("add")}>ADD</Button>
              <Button variant="danger" size="lg" icon={<Minus className="size-5" />} onClick={() => setAction("remove")}>REMOVE</Button>
              {allowed("stock.transfer") && <Button variant="secondary" size="lg" className="col-span-2" icon={<Repeat2 className="size-5" />} onClick={() => setAction("transfer")}>TRANSFER</Button>}
              {allowed("stock.adjust") && <Button variant="secondary" className="col-span-2" icon={<SlidersHorizontal className="size-4" />} onClick={() => setAction("adjust")}>Stock adjustment</Button>}
            </div>
            {allowed("products.edit") && (
              <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-100 pt-3">
                <LinkButton href={`/products/${p.id}/edit`} size="sm" icon={<Pencil className="size-4" />}>Edit</LinkButton>
                <LinkButton href={`/labels?ids=${p.id}`} size="sm" icon={<Tag className="size-4" />}>Print label</LinkButton>
                {!p.barcode && <Button size="sm" variant="secondary" className="col-span-2" icon={<Barcode className="size-4" />} onClick={assignBarcode}>Generate internal barcode</Button>}
                {allowed("products.delete") && (p.active
                  ? <Button size="sm" variant="ghost" className="col-span-2 text-red-600" icon={<Trash2 className="size-4" />} onClick={remove}>Delete / archive</Button>
                  : <Button size="sm" variant="ghost" className="col-span-2" icon={<ArchiveRestore className="size-4" />} onClick={restoreProduct}>Restore</Button>)}
              </div>
            )}
          </Card>
          <Card title="Stock by location" padded={false}>
            {levels.filter((l) => l.quantity !== 0).length === 0 ? <p className="p-4 text-sm text-slate-500">No stock.</p> : (
              <ul className="divide-y divide-slate-100">
                {levels.filter((l) => l.quantity !== 0).map((l) => (
                  <li key={l.id} className="flex items-center justify-between px-4 py-2.5 text-sm">
                    <span>{l.location_path ?? "Unassigned"}{l.location_id === p.location_id && <span className="ml-2 text-xs text-slate-400">main</span>}</span>
                    <span className="font-bold tabular">{l.quantity}</span>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      </div>

      <Card title="Stock history" actions={<span className="text-xs text-slate-400">{hist?.count ?? 0} movements</span>}>
        {!hist ? <PageLoader /> : hist.rows.length === 0 ? <EmptyState title="No movements yet" /> : (
          <>
            <MovementTable rows={hist.rows} showProduct={false} />
            {hist.count > 25 && (
              <div className="mt-3 flex justify-end gap-2 text-sm">
                <button disabled={page === 0} onClick={() => setPage(page - 1)} className="rounded-lg border px-3 py-1.5 font-semibold disabled:opacity-40">Newer</button>
                <button disabled={(page + 1) * 25 >= hist.count} onClick={() => setPage(page + 1)} className="rounded-lg border px-3 py-1.5 font-semibold disabled:opacity-40">Older</button>
              </div>
            )}
          </>
        )}
        <p className="mt-3 text-xs text-slate-400">Created {fmtDateTime(p.created_at)} · Updated {fmtDateTime(p.updated_at)}</p>
      </Card>

      {action && <StockActionSheet open product={p} action={action} onClose={() => setAction(null)} />}
    </div>
  );
}

function Info({ label, value, sub }: { label: string; value: React.ReactNode; sub?: string }) {
  return (
    <div>
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</dt>
      <dd className="mt-0.5 font-medium" dir="auto">{value}</dd>
      {sub && <dd className="text-xs text-slate-400">{sub}</dd>}
    </div>
  );
}
