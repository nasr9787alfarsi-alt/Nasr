"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Camera, Lock, LockOpen, Trash2 } from "lucide-react";
import { FORMAT_LABELS, guessFormat, normalizeBarcode } from "@/lib/barcode";
import { findByCode, useCategories, useSuppliers } from "@/lib/queries";
import { uploadProductImage } from "@/lib/images";
import { errorMessage, type AppError } from "@/lib/errors";
import type { Product } from "@/lib/types";
import { LocationSelect } from "./LocationSelect";
import { ProductImage } from "./ProductImage";
import { Button, ErrorBox, Field, Input, Select, Textarea } from "./ui";

export interface ProductFormValues {
  name: string; sku: string; barcode: string; barcode_format: string; category_id: string | null; image_url: string | null;
  initial_quantity: number; minimum_stock: number; location_id: string | null; purchase_price: string; selling_price: string;
  supplier_id: string | null; unit: string; notes: string;
  part_number: string; critical_stock: number; expiry_date: string;
}

interface Duplicate { id: string; name: string; sku: string | null; current_stock: number }

export function emptyValues(barcode = "", format = ""): ProductFormValues {
  return { name: "", sku: "", barcode, barcode_format: format && format !== "manual" ? format : guessFormat(barcode) === "manual" ? "" : guessFormat(barcode),
    category_id: null, image_url: null, initial_quantity: 0, minimum_stock: 0, location_id: null, purchase_price: "", selling_price: "",
    supplier_id: null, unit: "pcs", notes: "", part_number: "", critical_stock: 0, expiry_date: "" };
}

export function valuesFromProduct(p: Product): ProductFormValues {
  return { name: p.name, sku: p.sku ?? "", barcode: p.barcode ?? "", barcode_format: p.barcode_format ?? "", category_id: p.category_id,
    image_url: p.image_url, initial_quantity: 0, minimum_stock: p.minimum_stock, location_id: p.location_id,
    purchase_price: p.purchase_price?.toString() ?? "", selling_price: p.selling_price?.toString() ?? "", supplier_id: p.supplier_id,
    unit: p.unit, notes: p.notes ?? "", part_number: p.part_number ?? "", critical_stock: p.critical_stock ?? 0, expiry_date: p.expiry_date ?? "" };
}

export function ProductForm({ initial, mode, productId, barcodeLocked: lockedInitially, onSubmit, submitLabel }: {
  initial: ProductFormValues; mode: "create" | "edit"; productId?: string; barcodeLocked?: boolean;
  onSubmit: (v: ProductFormValues) => Promise<void>; submitLabel: string;
}) {
  const [v, setV] = useState<ProductFormValues>(initial);
  const [locked, setLocked] = useState(!!lockedInitially);
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<AppError | null>(null);
  const [dup, setDup] = useState<Duplicate | null>(null);
  const { data: categories = [] } = useCategories();
  const { data: suppliers = [] } = useSuppliers();
  const set = <K extends keyof ProductFormValues>(k: K, val: ProductFormValues[K]) => setV((x) => ({ ...x, [k]: val }));

  // Duplicate barcode detection while typing / on load.
  useEffect(() => {
    const code = v.barcode.trim();
    if (!code) { setDup(null); return; }
    const t = setTimeout(async () => {
      try {
        const { product } = await findByCode(code, v.barcode_format || null);
        // findByCode also matches SKU; only barcode matches count as duplicates here.
        const same = product && product.barcode_normalized === normalizeBarcode(code, v.barcode_format || null);
        setDup(same && product.id !== productId ? { id: product.id, name: product.name, sku: product.sku, current_stock: product.current_stock } : null);
      } catch { /* offline: server will check */ }
    }, 350);
    return () => clearTimeout(t);
  }, [v.barcode, v.barcode_format, productId]);

  async function onImage(file?: File) {
    if (!file) return;
    setUploading(true); setError(null);
    try { set("image_url", await uploadProductImage(file)); }
    catch (e) { setError({ message: `Image upload failed: ${errorMessage(e)}` }); }
    finally { setUploading(false); }
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (dup) return;
    setBusy(true); setError(null);
    try {
      await onSubmit(v);
    } catch (err) {
      const ae = err as AppError;
      if ((ae.code === "DUPLICATE_BARCODE" || ae.code === "DUPLICATE_PART_NUMBER") && ae.details) setDup(ae.details as unknown as Duplicate);
      setError(ae);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-5">
      {error && !dup && <ErrorBox error={error} />}

      <div className="grid gap-4 md:grid-cols-[160px_1fr]">
        <div className="flex flex-col items-center gap-2">
          <ProductImage src={v.image_url} alt="Product" className="size-36" />
          <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-semibold">
            <Camera className="size-4" /> {uploading ? "Uploading…" : v.image_url ? "Change" : "Add photo"}
            <input type="file" accept="image/*" capture="environment" className="hidden" disabled={uploading}
              onChange={(e) => { onImage(e.target.files?.[0]); e.target.value = ""; }} />
          </label>
          {v.image_url && <button type="button" className="inline-flex items-center gap-1 text-xs text-slate-500" onClick={() => set("image_url", null)}><Trash2 className="size-3" /> Remove</button>}
        </div>

        <div className="space-y-4">
          <Field label="Product name" required>
            <Input required value={v.name} onChange={(e) => set("name", e.target.value)} dir="auto" autoFocus={mode === "create"} placeholder="e.g. Samsung USB-C Cable 1m" />
          </Field>

          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Barcode" hint={v.barcode_format ? `Type: ${FORMAT_LABELS[v.barcode_format] ?? v.barcode_format}` : "EAN-13, UPC, Code 128, QR…"}>
              <div className="flex gap-2">
                <Input value={v.barcode} disabled={locked} className="font-mono"
                  onChange={(e) => { set("barcode", e.target.value); set("barcode_format", guessFormat(e.target.value) === "manual" ? "" : guessFormat(e.target.value)); }} />
                {lockedInitially && (
                  <Button type="button" variant="secondary" onClick={() => setLocked((l) => !l)} aria-label={locked ? "Unlock barcode" : "Lock barcode"}
                    icon={locked ? <Lock className="size-4" /> : <LockOpen className="size-4" />} />
                )}
              </div>
            </Field>
            <Field label="SKU" hint="Your internal code (optional)">
              <Input value={v.sku} onChange={(e) => set("sku", e.target.value)} className="font-mono" placeholder="CAB-001" />
            </Field>
            <Field label="Part number" hint="Manufacturer part number (optional, unique)">
              <Input value={v.part_number} onChange={(e) => set("part_number", e.target.value)} className="font-mono" placeholder="RL-24-A" />
            </Field>
          </div>

          {dup && (
            <div className="rounded-xl border-2 border-red-300 bg-red-50 p-4 text-sm">
              <p className="font-semibold text-red-800">{error?.code === "DUPLICATE_PART_NUMBER" ? "This part number already belongs to:" : "This barcode already belongs to:"}</p>
              <p className="mt-1 text-base font-bold" dir="auto">{dup.name}</p>
              <p className="text-slate-700">SKU: {dup.sku ?? "—"} · Current stock: {dup.current_stock}</p>
              <Link href={`/products/${dup.id}`} className="mt-3 inline-flex h-10 items-center rounded-lg bg-white px-4 font-semibold text-slate-900 ring-1 ring-slate-300">VIEW PRODUCT</Link>
            </div>
          )}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Field label="Category">
          <Select value={v.category_id ?? ""} onChange={(e) => set("category_id", e.target.value || null)}>
            <option value="">— None —</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Select>
        </Field>
        <Field label="Location">
          <LocationSelect value={v.location_id} onChange={(x) => set("location_id", x)} />
        </Field>
        <Field label="Supplier">
          <Select value={v.supplier_id ?? ""} onChange={(e) => set("supplier_id", e.target.value || null)}>
            <option value="">— None —</option>
            {suppliers.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </Select>
        </Field>
        {mode === "create" && (
          <Field label="Current quantity" hint="Recorded as an INITIAL stock movement">
            <Input inputMode="numeric" value={v.initial_quantity || ""} placeholder="0"
              onChange={(e) => set("initial_quantity", parseInt(e.target.value.replace(/\D/g, "") || "0", 10))} />
          </Field>
        )}
        <Field label="Minimum stock level" hint="Yellow (low) at or below this level">
          <Input inputMode="numeric" value={v.minimum_stock || ""} placeholder="0"
            onChange={(e) => set("minimum_stock", parseInt(e.target.value.replace(/\D/g, "") || "0", 10))} />
        </Field>
        <Field label="Critical stock level" hint="Red (critical) at or below this level"
          error={v.critical_stock > 0 && v.minimum_stock > 0 && v.critical_stock > v.minimum_stock ? "Critical level should not be above the minimum level." : null}>
          <Input inputMode="numeric" value={v.critical_stock || ""} placeholder="0"
            onChange={(e) => set("critical_stock", parseInt(e.target.value.replace(/\D/g, "") || "0", 10))} />
        </Field>
        <Field label="Expiry date" hint="Optional. Alerts before it expires">
          <Input type="date" value={v.expiry_date} onChange={(e) => set("expiry_date", e.target.value)} />
        </Field>
        <Field label="Unit">
          <Select value={v.unit} onChange={(e) => set("unit", e.target.value)}>
            {["pcs", "box", "pack", "set", "pair", "roll", "m", "kg", "L"].map((u) => <option key={u}>{u}</option>)}
          </Select>
        </Field>
        <Field label="Purchase price">
          <Input inputMode="decimal" value={v.purchase_price} onChange={(e) => set("purchase_price", e.target.value.replace(/[^\d.]/g, ""))} placeholder="0.00" />
        </Field>
        <Field label="Selling price">
          <Input inputMode="decimal" value={v.selling_price} onChange={(e) => set("selling_price", e.target.value.replace(/[^\d.]/g, ""))} placeholder="0.00" />
        </Field>
      </div>
      <Field label="Notes"><Textarea value={v.notes} onChange={(e) => set("notes", e.target.value)} dir="auto" /></Field>

      <Button type="submit" size="xl" block loading={busy} disabled={!!dup || uploading || !v.name.trim()}>{submitLabel}</Button>
    </form>
  );
}

export function toProductPayload(v: ProductFormValues) {
  const num = (s: string) => (s.trim() === "" ? null : Number(s));
  return {
    name: v.name.trim(), sku: v.sku.trim() || null, barcode: v.barcode.trim() || null, barcode_format: v.barcode.trim() ? (v.barcode_format || null) : null,
    category_id: v.category_id, image_url: v.image_url, minimum_stock: v.minimum_stock, purchase_price: num(v.purchase_price),
    selling_price: num(v.selling_price), supplier_id: v.supplier_id, unit: v.unit, notes: v.notes.trim() || null,
    part_number: v.part_number.trim() || null, critical_stock: v.critical_stock, expiry_date: v.expiry_date || null,
  };
}
