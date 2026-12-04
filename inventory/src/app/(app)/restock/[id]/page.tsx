"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { ChevronLeft, PackageCheck, Send, Trash2, XCircle } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { LocationSelect } from "@/components/LocationSelect";
import { ProductPicker } from "@/components/ProductPicker";
import { Badge, Button, Card, ErrorBox, Field, Input, PageHeader, PageLoader, Sheet } from "@/components/ui";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { RESTOCK_COLOR, fmtDate, fmtDateTime, newRequestId } from "@/lib/format";
import { useInvalidateStock, useRestockOrder } from "@/lib/queries";
import type { Product, RestockStatus } from "@/lib/types";

export default function RestockDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const qc = useQueryClient();
  const invalidateStock = useInvalidateStock();
  const { data: o, isLoading, error, refetch } = useRestockOrder(id);
  const [receiving, setReceiving] = useState(false);
  const refresh = () => { refetch(); qc.invalidateQueries({ queryKey: ["restock"] }); };
  const sb = getSupabase();

  if (isLoading) return <PageLoader />;
  if (error || !o) return <ErrorBox error={error ?? { message: "Not found" }} />;
  const editable = o.status === "draft" || o.status === "ordered";
  const items = o.restock_items ?? [];
  const total = items.reduce((s, i) => s + i.quantity * Number(i.cost ?? 0), 0);

  async function setStatus(s: RestockStatus) {
    if (s === "cancelled" && !confirm("Cancel this order?")) return;
    const { error } = await sb.rpc("restock_set_status", { p_order_id: o!.id, p_status: s });
    if (error) return toast.error(errorMessage(error));
    toast.success(`Order ${s}`); refresh();
  }
  async function del() {
    if (!confirm("Delete this draft?")) return;
    const { error } = await sb.from("restock_orders").delete().eq("id", o!.id);
    if (error) return toast.error(errorMessage(error));
    qc.invalidateQueries({ queryKey: ["restock"] }); router.replace("/restock");
  }
  async function addItem(p: Product) {
    const { error } = await sb.from("restock_items").insert({ restock_order_id: o!.id, product_id: p.id, quantity: Math.max(1, p.minimum_stock * 2 - p.current_stock), cost: p.purchase_price });
    if (error) return toast.error(errorMessage(error));
    refresh();
  }
  async function updateItem(itemId: string, patch: { quantity?: number; cost?: number | null }) {
    const { error } = await sb.from("restock_items").update(patch).eq("id", itemId);
    if (error) toast.error(errorMessage(error)); else refresh();
  }
  async function removeItem(itemId: string) {
    const { error } = await sb.from("restock_items").delete().eq("id", itemId);
    if (error) toast.error(errorMessage(error)); else refresh();
  }

  return (
    <RequirePermission perm="restock.manage">
      <div className="mx-auto max-w-4xl space-y-4">
        <Link href="/restock" className="inline-flex items-center gap-1 text-sm font-medium text-slate-500"><ChevronLeft className="size-4" />Restock</Link>
        <PageHeader title={<span className="font-mono">{o.reference}</span>}
          subtitle={<span className="flex flex-wrap items-center gap-2"><Badge color={RESTOCK_COLOR[o.status]} className="uppercase">{o.status}</Badge>{o.suppliers?.name ?? "No supplier"}{o.expected_date && ` · expected ${fmtDate(o.expected_date)}`}</span>}
          actions={<>
            {o.status === "draft" && <Button variant="secondary" icon={<Send className="size-4" />} onClick={() => setStatus("ordered")} disabled={!items.length}>Mark ordered</Button>}
            {editable && <Button variant="success" icon={<PackageCheck className="size-4" />} onClick={() => setReceiving(true)} disabled={!items.length}>Receive stock</Button>}
            {editable && <Button variant="ghost" icon={<XCircle className="size-4" />} onClick={() => setStatus("cancelled")}>Cancel</Button>}
            {o.status === "draft" && <Button variant="ghost" className="text-red-600" icon={<Trash2 className="size-4" />} onClick={del}>Delete</Button>}
          </>} />

        <Card title="Items" padded={false}>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left text-xs font-semibold uppercase text-slate-500">
                <tr><th className="px-4 py-2">Product</th><th className="px-3 py-2 text-right">Current</th><th className="px-3 py-2 text-right">Ordered</th><th className="px-3 py-2 text-right">Received</th><th className="px-3 py-2 text-right">Unit cost</th><th className="px-3 py-2" /></tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.map((i) => (
                  <tr key={i.id}>
                    <td className="px-4 py-2"><Link href={`/products/${i.product_id}`} className="font-semibold" dir="auto">{i.products?.name}</Link><div className="font-mono text-xs text-slate-500">{i.products?.sku ?? i.products?.barcode}</div></td>
                    <td className="px-3 py-2 text-right tabular">{i.products?.current_stock}</td>
                    <td className="px-3 py-2 text-right">
                      {editable && i.received_quantity === 0
                        ? <Input className="ml-auto h-9 w-20 text-right" defaultValue={i.quantity} inputMode="numeric" onBlur={(e) => { const v = parseInt(e.target.value, 10); if (v > 0 && v !== i.quantity) updateItem(i.id, { quantity: v }); }} />
                        : <span className="tabular">{i.quantity}</span>}
                    </td>
                    <td className="px-3 py-2 text-right tabular">{i.received_quantity}</td>
                    <td className="px-3 py-2 text-right">
                      {editable
                        ? <Input className="ml-auto h-9 w-24 text-right" defaultValue={i.cost ?? ""} inputMode="decimal" onBlur={(e) => { const v = e.target.value === "" ? null : Number(e.target.value); if (v !== i.cost) updateItem(i.id, { cost: v }); }} />
                        : <span className="tabular">{i.cost ?? "—"}</span>}
                    </td>
                    <td className="px-3 py-2">{editable && i.received_quantity === 0 && <button onClick={() => removeItem(i.id)} className="rounded p-1.5 text-red-500 hover:bg-red-50" aria-label="Remove"><Trash2 className="size-4" /></button>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {editable && <div className="border-t border-slate-100 p-4"><ProductPicker onPick={addItem} exclude={items.map((i) => i.product_id)} /></div>}
          <div className="border-t border-slate-100 px-4 py-3 text-right text-sm">Total cost: <b className="tabular">{total.toFixed(2)}</b></div>
        </Card>
        {o.notes && <Card title="Notes"><p className="text-sm" dir="auto">{o.notes}</p></Card>}
        <p className="text-xs text-slate-400">Created {fmtDateTime(o.created_at)}{o.ordered_at && ` · Ordered ${fmtDateTime(o.ordered_at)}`}{o.received_at && ` · Received ${fmtDateTime(o.received_at)}`}</p>

        <ReceiveSheet open={receiving} onClose={() => setReceiving(false)} orderId={o.id}
          items={items.map((i) => ({ id: i.id, name: i.products?.name ?? "", remaining: i.quantity - i.received_quantity }))}
          onDone={() => { setReceiving(false); refresh(); invalidateStock(); }} />
      </div>
    </RequirePermission>
  );
}

function ReceiveSheet({ open, onClose, orderId, items, onDone }: { open: boolean; onClose: () => void; orderId: string; items: { id: string; name: string; remaining: number }[]; onDone: () => void }) {
  const [location, setLocation] = useState<string | null>(null);
  const [qty, setQty] = useState<Record<string, number>>({});
  const [busy, setBusy] = useState(false);
  const [requestId, setRequestId] = useState(newRequestId);
  useEffect(() => {
    if (open) { setQty(Object.fromEntries(items.map((i) => [i.id, Math.max(0, i.remaining)]))); setRequestId(newRequestId()); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);
  async function receive() {
    setBusy(true);
    const { data, error } = await getSupabase().rpc("restock_receive", {
      p_order_id: orderId, p_location_id: location, p_request_id: requestId,
      p_items: Object.entries(qty).map(([item_id, quantity]) => ({ item_id, quantity })),
    });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    toast.success(`Received ${(data as { received_units: number }).received_units} units into stock`);
    onDone();
  }
  return (
    <Sheet open={open} onClose={onClose} title="Receive stock" wide
      footer={<Button size="xl" variant="success" block loading={busy} onClick={receive} disabled={!Object.values(qty).some((v) => v > 0)}>CONFIRM RECEIVE</Button>}>
      <div className="space-y-4">
        <Field label="Put into location" hint="Empty = each product's main location"><LocationSelect value={location} onChange={setLocation} emptyLabel="Product's main location" /></Field>
        <ul className="divide-y divide-slate-100">
          {items.map((i) => (
            <li key={i.id} className="flex items-center gap-3 py-2">
              <span className="flex-1 text-sm font-semibold" dir="auto">{i.name}<span className="block text-xs font-normal text-slate-500">{i.remaining} remaining</span></span>
              <Input className="w-24 text-right" inputMode="numeric" value={qty[i.id] ?? 0}
                onChange={(e) => setQty({ ...qty, [i.id]: parseInt(e.target.value.replace(/\D/g, "") || "0", 10) })} />
            </li>
          ))}
        </ul>
        <p className="text-xs text-slate-500">Inventory is updated immediately and recorded as RECEIVE movements. Partial deliveries are supported.</p>
      </div>
    </Sheet>
  );
}
