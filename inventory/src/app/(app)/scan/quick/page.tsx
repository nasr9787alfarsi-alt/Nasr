"use client";
import clsx from "clsx";
import Link from "next/link";
import { useCallback, useRef, useState } from "react";
import { toast } from "sonner";
import { AlertTriangle, ArrowLeft, CheckCircle2, CloudOff, Minus, Plus, Undo2, XCircle } from "lucide-react";
import { BarcodeScanner } from "@/components/scanner/BarcodeScanner";
import { ManualBarcodeInput } from "@/components/ManualBarcodeInput";
import { QtyStepper } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { findByCode, useInvalidateStock } from "@/lib/queries";
import { runStockOp, stockUndo } from "@/lib/stock";
import { enqueue } from "@/lib/offline";
import { fmtTime, newRequestId } from "@/lib/format";
import { useActiveStore } from "@/lib/stores";
import type { AppError } from "@/lib/errors";

interface LogEntry {
  id: string;
  at: Date;
  code: string;
  name?: string;
  kind: "add" | "remove";
  qty: number;
  before?: number;
  after?: number;
  status: "ok" | "queued" | "unknown" | "error" | "undone";
  movementId?: number;
  error?: string;
}

export default function QuickScanPage() {
  const { profile } = useAuth();
  const invalidate = useInvalidateStock();
  const { active } = useActiveStore();
  const [mode, setMode] = useState<"remove" | "add">("remove");
  const [qty, setQty] = useState(1);
  const [busy, setBusy] = useState(false);
  const [log, setLog] = useState<LogEntry[]>([]);
  const busyRef = useRef(false);

  const push = (e: LogEntry) => setLog((l) => [e, ...l].slice(0, 200));
  const patch = (id: string, p: Partial<LogEntry>) => setLog((l) => l.map((x) => (x.id === id ? { ...x, ...p } : x)));

  const handle = useCallback(async (code: string, format: string) => {
    if (busyRef.current) return;
    busyRef.current = true; setBusy(true);
    const requestId = newRequestId();
    try {
      const { product, fromCache } = await findByCode(code, format);
      if (!product) {
        push({ id: requestId, at: new Date(), code, kind: mode, qty, status: "unknown" });
        toast.error(`Unknown barcode ${code}`);
        return;
      }
      const op = { kind: mode, productId: product.id, quantity: qty, requestId, storeId: active?.id ?? null } as const;
      if (fromCache) {
        await enqueue({ ...op, productName: product.name, queuedAt: new Date().toISOString(), userId: profile!.id });
        push({ id: requestId, at: new Date(), code, name: product.name, kind: mode, qty, status: "queued" });
        return;
      }
      try {
        const r = await runStockOp(op);
        push({ id: requestId, at: new Date(), code, name: product.name, kind: mode, qty, before: r.stock_before, after: r.stock_after, status: "ok", movementId: r.id });
        if (r.status === "out_of_stock") toast.warning(`${product.name} is now out of stock`);
        invalidate();
      } catch (e) {
        const err = e as AppError;
        if (err.offline) {
          await enqueue({ ...op, productName: product.name, queuedAt: new Date().toISOString(), userId: profile!.id });
          push({ id: requestId, at: new Date(), code, name: product.name, kind: mode, qty, status: "queued" });
        } else {
          push({ id: requestId, at: new Date(), code, name: product.name, kind: mode, qty, status: "error", error: err.message });
          toast.error(err.message);
        }
      }
    } catch (e) {
      push({ id: requestId, at: new Date(), code, kind: mode, qty, status: "error", error: (e as AppError).message });
    } finally {
      busyRef.current = false; setBusy(false);
    }
  }, [mode, qty, profile, invalidate, active?.id]);

  async function undo(entry: LogEntry) {
    if (!entry.movementId) return;
    try {
      const r = await stockUndo(entry.movementId, newRequestId());
      patch(entry.id, { status: "undone", after: r.stock_after });
      invalidate();
      toast.success(`Undone: ${entry.name} back to ${r.stock_after}`);
    } catch (e) {
      toast.error((e as AppError).message);
    }
  }

  const ok = log.filter((l) => l.status === "ok" || l.status === "queued");
  const units = ok.reduce((s, l) => s + l.qty, 0);
  const last = log[0];

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <Link href="/scan" className="rounded-full p-2 hover:bg-slate-100" aria-label="Back"><ArrowLeft className="size-5" /></Link>
        <h1 className="flex-1 text-lg font-bold leading-tight sm:text-xl">QUICK SCAN</h1>
        <span className="rounded-full bg-slate-900 px-3 py-1 text-xs font-bold text-white tabular">{ok.length} scans · {units} units</span>
      </div>

      <div className="grid grid-cols-2 gap-2 rounded-2xl bg-slate-200 p-1">
        <button onClick={() => setMode("remove")} className={clsx("flex h-12 items-center justify-center gap-2 rounded-xl font-bold", mode === "remove" ? "bg-red-600 text-white shadow" : "text-slate-600")}>
          <Minus className="size-5" /> REMOVE
        </button>
        <button onClick={() => setMode("add")} className={clsx("flex h-12 items-center justify-center gap-2 rounded-xl font-bold", mode === "add" ? "bg-emerald-600 text-white shadow" : "text-slate-600")}>
          <Plus className="size-5" /> ADD
        </button>
      </div>
      <div>
        <span className="mb-1 block text-sm font-semibold text-slate-600">Quantity per scan</span>
        <QtyStepper value={qty} onChange={setQty} />
      </div>

      <BarcodeScanner continuous paused={busy} onDetected={(d) => handle(d.rawValue, d.format)}
        hint={`Each scan ${mode === "remove" ? "removes" : "adds"} ${qty}`}
        className="aspect-[4/3] max-h-[45dvh] w-full rounded-3xl" />

      {last && (
        <div className={clsx("flex items-center gap-3 rounded-2xl border-2 p-4",
          last.status === "ok" ? "border-emerald-300 bg-emerald-50" : last.status === "queued" ? "border-amber-300 bg-amber-50"
          : last.status === "undone" ? "border-slate-300 bg-slate-50" : "border-red-300 bg-red-50")}>
          <StatusIcon s={last.status} />
          <div className="min-w-0 flex-1">
            <div className="truncate font-bold" dir="auto">{last.name ?? "Unknown barcode"}</div>
            <div className="font-mono text-xs text-slate-500">{last.code}</div>
            {last.status === "error" && <div className="text-sm text-red-700">{last.error}</div>}
            {last.status === "queued" && <div className="text-sm text-amber-800">Offline — queued for sync</div>}
            {last.status === "unknown" && <Link className="text-sm font-semibold text-brand-700 underline" href={`/products/new?barcode=${encodeURIComponent(last.code)}`}>Create product</Link>}
          </div>
          {last.before !== undefined && last.status === "ok" && (
            <div className="text-right text-2xl font-bold tabular">{last.before}<span className="mx-1 text-slate-400">→</span>{last.after}</div>
          )}
        </div>
      )}

      <ManualBarcodeInput onSubmit={handle} />

      {log.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white">
          <div className="border-b border-slate-100 px-4 py-2 text-xs font-semibold uppercase tracking-wide text-slate-500">This session</div>
          <ul className="divide-y divide-slate-100">
            {log.map((l) => (
              <li key={l.id} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                <StatusIcon s={l.status} small />
                <div className="min-w-0 flex-1">
                  <div className="truncate font-medium" dir="auto">{l.name ?? l.code}</div>
                  <div className="text-xs text-slate-500">{fmtTime(l.at.toISOString())} · {l.kind === "remove" ? "−" : "+"}{l.qty}{l.after !== undefined && ` · now ${l.after}`}{l.status === "undone" && " · undone"}</div>
                </div>
                {l.status === "ok" && l.movementId && (
                  <button onClick={() => undo(l)} className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-2 py-1 text-xs font-semibold text-slate-700 active:bg-slate-100">
                    <Undo2 className="size-3.5" /> Undo
                  </button>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function StatusIcon({ s, small }: { s: LogEntry["status"]; small?: boolean }) {
  const c = small ? "size-5 shrink-0" : "size-9 shrink-0";
  if (s === "ok") return <CheckCircle2 className={clsx(c, "text-emerald-600")} />;
  if (s === "queued") return <CloudOff className={clsx(c, "text-amber-600")} />;
  if (s === "unknown") return <AlertTriangle className={clsx(c, "text-amber-600")} />;
  if (s === "undone") return <Undo2 className={clsx(c, "text-slate-500")} />;
  return <XCircle className={clsx(c, "text-red-600")} />;
}
