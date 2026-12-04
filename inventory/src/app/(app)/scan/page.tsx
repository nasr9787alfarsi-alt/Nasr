"use client";
import Link from "next/link";
import { Suspense, useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { AlertTriangle, Plus, ScanLine, Zap } from "lucide-react";
import { BarcodeScanner } from "@/components/scanner/BarcodeScanner";
import { ManualBarcodeInput } from "@/components/ManualBarcodeInput";
import { ProductScanCard } from "@/components/ProductScanCard";
import { StockActionSheet, type StockAction } from "@/components/StockActionSheet";
import { Button, ErrorBox, Spinner } from "@/components/ui";
import { useCanCreateProducts } from "@/lib/auth";
import { FORMAT_LABELS, normalizeBarcode } from "@/lib/barcode";
import { findByCode } from "@/lib/queries";
import { errorMessage } from "@/lib/errors";
import type { Product } from "@/lib/types";

type View =
  | { kind: "scanning" }
  | { kind: "looking"; code: string; format: string }
  | { kind: "found"; product: Product; code: string; fromCache: boolean }
  | { kind: "unknown"; code: string; format: string }
  | { kind: "error"; message: string; code: string; format: string };

function ScanPageInner() {
  const params = useSearchParams();
  const router = useRouter();
  const preset = params.get("action") as StockAction | null; // from dashboard quick actions
  const canCreate = useCanCreateProducts();
  const [view, setView] = useState<View>({ kind: "scanning" });
  const [action, setAction] = useState<StockAction | null>(null);

  const lookup = useCallback(async (code: string, format: string) => {
    setView({ kind: "looking", code, format });
    try {
      const { product, fromCache } = await findByCode(code, format);
      if (product) {
        setView({ kind: "found", product, code, fromCache });
        if (preset === "add" || preset === "remove") setAction(preset);
      } else {
        setView({ kind: "unknown", code, format });
      }
    } catch (e) {
      setView({ kind: "error", message: errorMessage(e), code, format });
    }
  }, [preset]);

  // Allow deep links like /scan?code=6291041500213
  useEffect(() => {
    const c = params.get("code");
    if (c) lookup(c, params.get("format") ?? "manual");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const scanning = view.kind === "scanning";
  const reset = () => { setAction(null); setView({ kind: "scanning" }); };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{preset === "remove" ? "Remove stock" : preset === "add" ? "Receive stock" : "Scan barcode"}</h1>
        <Link href="/scan/quick" className="inline-flex items-center gap-1.5 rounded-full bg-amber-100 px-3 py-1.5 text-sm font-bold text-amber-800">
          <Zap className="size-4" /> Quick Scan
        </Link>
      </div>

      <BarcodeScanner onDetected={(d) => lookup(d.rawValue, d.format)} paused={!scanning}
        className={scanning ? "aspect-[3/4] max-h-[62dvh] w-full rounded-3xl sm:aspect-video" : "h-28 w-full rounded-3xl"} />

      {scanning && <ManualBarcodeInput onSubmit={lookup} />}

      {view.kind === "looking" && (
        <div className="flex items-center justify-center gap-3 rounded-2xl bg-white p-6 shadow-sm"><Spinner /> Looking up <span className="font-mono">{view.code}</span>…</div>
      )}

      {view.kind === "found" && (
        <ProductScanCard product={view.product} fromCache={view.fromCache} onAction={setAction} />
      )}

      {view.kind === "unknown" && (
        <div className="rounded-2xl border-2 border-amber-300 bg-amber-50 p-5 text-center">
          <AlertTriangle className="mx-auto size-10 text-amber-500" />
          <h2 className="mt-2 text-xl font-bold tracking-wide text-amber-900">UNKNOWN BARCODE</h2>
          <p className="mt-3 text-sm text-amber-800">Barcode ({FORMAT_LABELS[view.format] ?? "Manual"})</p>
          <p className="font-mono text-2xl font-bold tracking-wider text-slate-900">{view.code}</p>
          {canCreate ? (
            <Button size="xl" block className="mt-5" icon={<Plus className="size-6" />}
              onClick={() => router.push(`/products/new?barcode=${encodeURIComponent(view.code)}&format=${encodeURIComponent(view.format)}`)}>
              CREATE PRODUCT
            </Button>
          ) : (
            <p className="mt-4 text-sm text-amber-900">This product is not in the system. Ask a manager to create it.</p>
          )}
          <p className="mt-3 text-xs text-amber-700">Normalised: {normalizeBarcode(view.code, view.format)}</p>
        </div>
      )}

      {view.kind === "error" && (
        <div className="space-y-3">
          <ErrorBox error={{ message: view.message }} onRetry={() => lookup(view.code, view.format)} />
        </div>
      )}

      {!scanning && (
        <Button size="xl" variant="secondary" block onClick={reset} icon={<ScanLine className="size-6" />}>SCAN NEXT</Button>
      )}

      {view.kind === "found" && action && (
        <StockActionSheet open product={view.product} action={action}
          onClose={() => setAction(null)}
          onDone={(r) => { if (r) setView({ ...view, product: { ...view.product, current_stock: r.stock_after, status: r.status ?? view.product.status } }); }} />
      )}
    </div>
  );
}

export default function ScanPage() {
  return <Suspense><ScanPageInner /></Suspense>;
}
