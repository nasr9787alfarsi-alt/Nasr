"use client";
import { Suspense, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Printer, Trash2 } from "lucide-react";
import { RequireRole } from "@/components/AppShell";
import { ProductPicker } from "@/components/ProductPicker";
import { Button, Card, Field, Input, PageHeader, Select } from "@/components/ui";
import { getSupabase } from "@/lib/supabase/client";
import type { Product } from "@/lib/types";

type Sym = "auto" | "qrcode" | "code128";
const SIZES = {
  "50x30": { w: 50, h: 30, label: "50 × 30 mm (standard)" },
  "40x25": { w: 40, h: 25, label: "40 × 25 mm (small)" },
  "70x40": { w: 70, h: 40, label: "70 × 40 mm (shelf)" },
  "a4-24": { w: 70, h: 37, label: "A4 sheet, 3 × 8 (70 × 37 mm)" },
} as const;

// Pick a bwip-js encoder for the product's real barcode. Retail codes are
// printed exactly as they are (EAN-13 stays EAN-13).
function encoderFor(p: Product, sym: Sym): { bcid: string; text: string } | null {
  const value = p.barcode ?? p.sku;
  if (!value) return null;
  if (sym === "qrcode") return { bcid: "qrcode", text: value };
  if (sym === "code128" || !p.barcode) return { bcid: "code128", text: value };
  const map: Record<string, string> = { ean_13: "ean13", ean_8: "ean8", upc_a: "upca", upc_e: "upce", code_39: "code39", qr_code: "qrcode", code_128: "code128" };
  return { bcid: map[p.barcode_format ?? ""] ?? (/^\d{13}$/.test(p.barcode) ? "ean13" : "code128"), text: p.barcode };
}

function Labels() {
  const params = useSearchParams();
  const [items, setItems] = useState<{ p: Product; copies: number }[]>([]);
  const [size, setSize] = useState<keyof typeof SIZES>("50x30");
  const [sym, setSym] = useState<Sym>("auto");
  const [showPrice, setShowPrice] = useState(false);
  const [showLoc, setShowLoc] = useState(true);
  const [svgs, setSvgs] = useState<Record<string, string>>({});

  useEffect(() => {
    const ids = params.get("ids")?.split(",").filter(Boolean);
    if (!ids?.length) return;
    getSupabase().from("product_overview").select("*").in("id", ids).then(({ data }) => {
      if (data) setItems((data as Product[]).map((p) => ({ p, copies: 1 })));
    });
  }, [params]);

  useEffect(() => {
    let cancelled = false;
    import("bwip-js/browser").then((bwip) => {
      const out: Record<string, string> = {};
      for (const { p } of items) {
        const enc = encoderFor(p, sym);
        if (!enc) continue;
        try {
          out[p.id] = bwip.toSVG({ bcid: enc.bcid, text: enc.text, includetext: enc.bcid !== "qrcode", textxalign: "center", height: 10, scale: 2 });
        } catch {
          try { out[p.id] = bwip.toSVG({ bcid: "code128", text: enc.text, includetext: true, textxalign: "center", height: 10 }); } catch { /* skip */ }
        }
      }
      if (!cancelled) setSvgs(out);
    });
    return () => { cancelled = true; };
  }, [items, sym]);

  const dims = SIZES[size];
  const sheet = size === "a4-24";
  const labels = useMemo(() => items.flatMap(({ p, copies }) => Array.from({ length: copies }, (_, i) => ({ p, key: `${p.id}-${i}` }))), [items]);
  const missing = items.filter(({ p }) => !p.barcode && !p.sku);

  return (
    <div>
      <div className="no-print">
        <PageHeader title="Barcode labels" subtitle="Manufacturer barcodes (EAN-13, UPC…) are printed unchanged. Products without one get Code 128 / QR from their internal code."
          actions={<Button icon={<Printer className="size-4" />} disabled={!labels.length} onClick={() => window.print()}>Print {labels.length} label{labels.length === 1 ? "" : "s"}</Button>} />
        <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
          <Card title="Products">
            <ProductPicker onPick={(p) => setItems((x) => x.some((i) => i.p.id === p.id) ? x : [...x, { p, copies: 1 }])} exclude={items.map((i) => i.p.id)} />
            <ul className="mt-3 divide-y divide-slate-100">
              {items.map(({ p, copies }, idx) => (
                <li key={p.id} className="flex items-center gap-3 py-2">
                  <div className="min-w-0 flex-1"><div className="truncate font-semibold" dir="auto">{p.name}</div><div className="font-mono text-xs text-slate-500">{p.barcode ?? p.sku ?? "no code"}</div></div>
                  <Input className="h-9 w-20 text-right" type="number" min={1} max={500} value={copies}
                    onChange={(e) => setItems(items.map((x, j) => j === idx ? { ...x, copies: Math.max(1, Math.min(500, +e.target.value || 1)) } : x))} />
                  <button onClick={() => setItems(items.filter((_, j) => j !== idx))} className="rounded p-2 text-red-500 hover:bg-red-50" aria-label="Remove"><Trash2 className="size-4" /></button>
                </li>
              ))}
            </ul>
            {missing.length > 0 && <p className="mt-2 text-sm text-amber-700">{missing.length} product(s) have no barcode or SKU — open the product and use “Generate internal barcode”.</p>}
          </Card>
          <Card title="Layout">
            <div className="space-y-3">
              <Field label="Label size"><Select value={size} onChange={(e) => setSize(e.target.value as keyof typeof SIZES)}>{Object.entries(SIZES).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}</Select></Field>
              <Field label="Symbology"><Select value={sym} onChange={(e) => setSym(e.target.value as Sym)}>
                <option value="auto">Product barcode (keep original type)</option><option value="code128">Code 128</option><option value="qrcode">QR code</option>
              </Select></Field>
              <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={showLoc} onChange={(e) => setShowLoc(e.target.checked)} /> Show location</label>
              <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={showPrice} onChange={(e) => setShowPrice(e.target.checked)} /> Show selling price</label>
            </div>
          </Card>
        </div>
        <h2 className="mb-2 mt-6 text-sm font-semibold uppercase text-slate-500">Preview</h2>
      </div>

      <style>{`@media print { @page { size: ${sheet ? "A4" : `${dims.w}mm ${dims.h}mm`}; margin: ${sheet ? "10mm 0 0 0" : "0"}; } header, nav, aside { display: none !important; } main { padding: 0 !important; max-width: none !important; } }`}</style>
      <div className={sheet ? "grid grid-cols-3 gap-0 bg-white print:w-[210mm]" : "flex flex-wrap gap-3 print:block print:gap-0"}>
        {labels.map(({ p, key }) => (
          <div key={key} className="flex flex-col items-center justify-center overflow-hidden border border-dashed border-slate-300 bg-white p-[2mm] text-center text-black print:border-0"
            style={{ width: `${dims.w}mm`, height: `${dims.h}mm`, breakAfter: sheet ? "auto" : "page" }}>
            <div className="w-full truncate text-[8pt] font-bold leading-tight" dir="auto">{p.name}</div>
            {svgs[p.id]
              ? <div className="flex min-h-0 w-full flex-1 items-center justify-center [&>svg]:max-h-full [&>svg]:max-w-full" dangerouslySetInnerHTML={{ __html: svgs[p.id] }} />
              : <div className="flex-1 text-[7pt] text-slate-500">no code</div>}
            <div className="flex w-full justify-between text-[6.5pt] leading-tight">
              <span className="truncate">{p.sku ?? ""}{showLoc && p.location_label ? ` · ${p.location_label}` : ""}</span>
              {showPrice && p.selling_price != null && <b>{Number(p.selling_price).toFixed(2)}</b>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function LabelsPage() {
  return <RequireRole min="manager"><Suspense><Labels /></Suspense></RequireRole>;
}
