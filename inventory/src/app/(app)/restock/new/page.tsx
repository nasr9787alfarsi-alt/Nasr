"use client";
import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { toast } from "sonner";
import { Trash2 } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { ProductPicker } from "@/components/ProductPicker";
import { Button, Card, Field, Input, PageHeader, Select, Textarea } from "@/components/ui";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { useSuppliers } from "@/lib/queries";
import type { Product } from "@/lib/types";

interface Line { product: Pick<Product, "id" | "name" | "current_stock" | "minimum_stock" | "purchase_price" | "supplier_id">; quantity: number; cost: string }

const suggest = (p: Line["product"]) => Math.max(1, p.minimum_stock * 2 - p.current_stock);

function NewRestock() {
  const params = useSearchParams();
  const router = useRouter();
  const { data: suppliers = [] } = useSuppliers();
  const [supplierId, setSupplierId] = useState<string>("");
  const [expected, setExpected] = useState("");
  const [notes, setNotes] = useState("");
  const [lines, setLines] = useState<Line[]>([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const id = params.get("product");
    if (!id) return;
    getSupabase().from("products").select("id,name,current_stock,minimum_stock,purchase_price,supplier_id").eq("id", id).single().then(({ data }) => {
      if (!data) return;
      setLines([{ product: data, quantity: suggest(data), cost: data.purchase_price?.toString() ?? "" }]);
      if (data.supplier_id) setSupplierId(data.supplier_id);
    });
  }, [params]);

  const add = (p: Product) => {
    if (lines.some((l) => l.product.id === p.id)) return;
    setLines([...lines, { product: p, quantity: suggest(p), cost: p.purchase_price?.toString() ?? "" }]);
    if (!supplierId && p.supplier_id) setSupplierId(p.supplier_id);
  };

  async function save() {
    if (!lines.length) return;
    setBusy(true);
    const sb = getSupabase();
    try {
      const { data: order, error } = await sb.from("restock_orders")
        .insert({ supplier_id: supplierId || null, expected_date: expected || null, notes: notes || null }).select("id").single();
      if (error) throw error;
      const { error: e2 } = await sb.from("restock_items").insert(lines.map((l) => ({
        restock_order_id: order.id, product_id: l.product.id, quantity: l.quantity, cost: l.cost === "" ? null : Number(l.cost),
      })));
      if (e2) { await sb.from("restock_orders").delete().eq("id", order.id); throw e2; }
      toast.success("Restock draft created");
      router.replace(`/restock/${order.id}`);
    } catch (e) {
      toast.error(errorMessage(e));
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <PageHeader title="New restock order" />
      <Card>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Supplier">
            <Select value={supplierId} onChange={(e) => setSupplierId(e.target.value)}>
              <option value="">— None —</option>
              {suppliers.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </Select>
          </Field>
          <Field label="Expected date"><Input type="date" value={expected} onChange={(e) => setExpected(e.target.value)} /></Field>
        </div>
        <Field label="Notes" className="mt-4"><Textarea value={notes} onChange={(e) => setNotes(e.target.value)} /></Field>
      </Card>
      <Card title="Products">
        <ProductPicker onPick={add} exclude={lines.map((l) => l.product.id)} />
        <ul className="mt-3 divide-y divide-slate-100">
          {lines.map((l, i) => (
            <li key={l.product.id} className="flex flex-wrap items-end gap-3 py-3">
              <div className="min-w-40 flex-1">
                <div className="font-semibold" dir="auto">{l.product.name}</div>
                <div className="text-xs text-slate-500">Current {l.product.current_stock} · Min {l.product.minimum_stock}</div>
              </div>
              <Field label="Quantity" className="w-24"><Input inputMode="numeric" value={l.quantity} onChange={(e) => setLines(lines.map((x, j) => j === i ? { ...x, quantity: Math.max(1, parseInt(e.target.value.replace(/\D/g, "") || "1", 10)) } : x))} /></Field>
              <Field label="Unit cost" className="w-28"><Input inputMode="decimal" value={l.cost} onChange={(e) => setLines(lines.map((x, j) => j === i ? { ...x, cost: e.target.value.replace(/[^\d.]/g, "") } : x))} /></Field>
              <button onClick={() => setLines(lines.filter((_, j) => j !== i))} className="mb-1 rounded-lg p-2 text-red-500 hover:bg-red-50" aria-label="Remove"><Trash2 className="size-4" /></button>
            </li>
          ))}
        </ul>
        {!lines.length && <p className="py-4 text-center text-sm text-slate-500">Search and add products above.</p>}
      </Card>
      <Button size="xl" block loading={busy} disabled={!lines.length} onClick={save}>Save as draft</Button>
    </div>
  );
}

export default function NewRestockPage() {
  return <RequirePermission perm="restock.manage"><Suspense><NewRestock /></Suspense></RequirePermission>;
}
