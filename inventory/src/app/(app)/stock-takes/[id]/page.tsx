"use client";
import clsx from "clsx";
import { useParams } from "next/navigation";
import { useMemo, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import Link from "next/link";
import { ArrowLeft, Camera, CheckCircle2, Search, XCircle } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { ManualBarcodeInput } from "@/components/ManualBarcodeInput";
import { BarcodeScanner } from "@/components/scanner/BarcodeScanner";
import { Badge, Button, Card, EmptyState, ErrorBox, Input, PageHeader, PageLoader, QtyStepper } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";
import { fmtDateTime } from "@/lib/format";
import { useInvalidateStock } from "@/lib/queries";
import type { StockCount, StockCountLine } from "@/lib/types";

export default function StockTakePage() {
  return <RequirePermission perm={["stock_count.perform", "stock_count.manage"]}><Inner /></RequirePermission>;
}

function Inner() {
  const { id } = useParams<{ id: string }>();
  const { allowed } = useAuth();
  const invalidate = useInvalidateStock();
  const [camera, setCamera] = useState(false);
  const [qty, setQty] = useState(1);
  const [filter, setFilter] = useState("");
  const [only, setOnly] = useState<"all" | "uncounted" | "diff">("all");
  const [busy, setBusy] = useState<string | null>(null);
  const [last, setLast] = useState<{ ok: boolean; text: string } | null>(null);
  const scanning = useRef(false);

  const count = useQuery({ queryKey: ["stock-count", id], queryFn: async () => {
    const { data, error } = await getSupabase().from("stock_counts").select("*").eq("id", id).single();
    if (error) throw toAppError(error); return data as StockCount;
  } });
  const lines = useQuery({ queryKey: ["stock-count-lines", id], refetchInterval: 15_000, queryFn: async () => {
    const { data, error } = await getSupabase().rpc("stock_count_lines_view", { p_count_id: id });
    if (error) throw toAppError(error); return data as StockCountLine[];
  } });

  const rows = useMemo(() => {
    const s = filter.trim().toLowerCase();
    return (lines.data ?? []).filter((l) =>
      (!s || [l.product_name, l.sku, l.part_number, l.barcode, l.location_label].some((v) => v?.toLowerCase().includes(s)))
      && (only === "all" || (only === "uncounted" ? l.counted === null : l.counted !== null && l.difference !== null && l.difference !== 0)));
  }, [lines.data, filter, only]);

  if (count.isLoading || lines.isLoading) return <PageLoader />;
  if (count.error) return <ErrorBox error={count.error} />;
  if (lines.error) return <ErrorBox error={lines.error} />;
  const c = count.data!;
  const isOpen = c.status === "open";
  const all = lines.data ?? [];
  const counted = all.filter((l) => l.counted !== null).length;
  const diffs = all.filter((l) => l.counted !== null && l.difference !== null && l.difference !== 0);
  const showExpected = all.some((l) => l.expected !== null);

  async function scan(code: string) {
    if (scanning.current) return;
    scanning.current = true; setBusy("scan");
    const { data, error } = await getSupabase().rpc("stock_count_scan", { p_count_id: id, p_code: code, p_quantity: qty, p_request_id: crypto.randomUUID() });
    scanning.current = false; setBusy(null);
    if (error) { setLast({ ok: false, text: errorMessage(error) }); navigator.vibrate?.(200); return; }
    const r = data as { product_name: string; counted: number };
    setLast({ ok: true, text: `${r.product_name}: counted ${r.counted}` }); navigator.vibrate?.(40);
    lines.refetch();
  }
  async function setCounted(line: StockCountLine, value: string) {
    const n = value.trim() === "" ? null : Number(value);
    if (n !== null && (!Number.isInteger(n) || n < 0)) return toast.error("Enter a whole number ≥ 0");
    if (n === line.counted) return;
    const { error } = await getSupabase().rpc("stock_count_set", { p_line_id: line.id, p_counted: n });
    if (error) return toast.error(errorMessage(error));
    lines.refetch();
  }
  async function apply() {
    if (!confirm(`Post ${diffs.length} difference${diffs.length === 1 ? "" : "s"} as stock adjustments? Uncounted items are left unchanged. This closes the stock-take.`)) return;
    setBusy("apply");
    const { data, error } = await getSupabase().rpc("stock_count_apply", { p_count_id: id });
    setBusy(null);
    if (error) return toast.error(errorMessage(error));
    const r = data as { adjusted_lines: number; net_change: number };
    toast.success(`Applied: ${r.adjusted_lines} adjustments (net ${r.net_change > 0 ? "+" : ""}${r.net_change}).`);
    count.refetch(); lines.refetch(); invalidate();
  }
  async function cancel() {
    if (!confirm("Cancel this stock-take? No stock is changed.")) return;
    const { error } = await getSupabase().rpc("stock_count_cancel", { p_count_id: id });
    if (error) return toast.error(errorMessage(error));
    count.refetch();
  }

  return (
    <div className="mx-auto max-w-5xl space-y-4">
      <PageHeader back={<Link href="/stock-takes" className="mb-1 inline-flex items-center gap-1 text-sm font-semibold text-brand-600"><ArrowLeft className="size-4" />Stock-takes</Link>} title={<span className="flex items-center gap-2">{c.reference} <Badge color={isOpen ? "blue" : c.status === "applied" ? "green" : "slate"}>{c.status}</Badge></span>}
        subtitle={`Started ${fmtDateTime(c.created_at)}${c.closed_at ? ` · closed ${fmtDateTime(c.closed_at)}` : ""}${c.notes ? ` · ${c.notes}` : ""}`}
        actions={isOpen && (
          <div className="flex gap-2">
            {allowed("stock_count.manage") && <Button variant="ghost" onClick={cancel}>Cancel</Button>}
            {allowed("stock_count.apply") && <Button loading={busy === "apply"} disabled={!counted} onClick={apply}>Apply differences ({diffs.length})</Button>}
          </div>
        )} />

      <div className="grid grid-cols-3 gap-3">
        <Card><div className="text-xs text-slate-500">Items</div><div className="text-2xl font-bold tabular-nums">{all.length}</div></Card>
        <Card><div className="text-xs text-slate-500">Counted</div><div className="text-2xl font-bold tabular-nums">{counted}<span className="text-base text-slate-400"> / {all.length}</span></div></Card>
        <Card><div className="text-xs text-slate-500">Differences</div><div className={clsx("text-2xl font-bold tabular-nums", diffs.length && showExpected ? "text-amber-700" : "")}>{showExpected ? diffs.length : "hidden"}</div></Card>
      </div>

      {isOpen && allowed("stock_count.perform") && (
        <Card title="Count by scanning" actions={<Button size="sm" variant="secondary" icon={<Camera className="size-4" />} onClick={() => setCamera(!camera)}>{camera ? "Hide camera" : "Camera"}</Button>}>
          <div className="space-y-3">
            <div className="flex flex-wrap items-end gap-3">
              <div><span className="mb-1 block text-xs font-semibold text-slate-600">Each scan adds</span><QtyStepper value={qty} onChange={setQty} /></div>
              <div className="min-w-60 flex-1"><ManualBarcodeInput onSubmit={(code) => scan(code)} /></div>
            </div>
            {camera && <BarcodeScanner continuous paused={busy === "scan"} onDetected={(d) => scan(d.rawValue)} hint={`Each scan counts ${qty}`} className="aspect-[4/3] max-h-[40dvh] w-full rounded-2xl" />}
            {last && (
              <div className={clsx("flex items-center gap-2 rounded-xl p-3 text-sm font-semibold", last.ok ? "bg-emerald-50 text-emerald-800" : "bg-red-50 text-red-800")}>
                {last.ok ? <CheckCircle2 className="size-4" /> : <XCircle className="size-4" />}{last.text}
              </div>
            )}
          </div>
        </Card>
      )}

      <Card padded={false}>
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-100 p-3">
          <div className="relative min-w-52 flex-1"><Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-400" />
            <Input className="pl-9" placeholder="Filter by name, code, location" value={filter} onChange={(e) => setFilter(e.target.value)} /></div>
          {(["all", "uncounted", ...(showExpected ? ["diff"] : [])] as const).map((k) => (
            <button key={k} onClick={() => setOnly(k as typeof only)} className={clsx("rounded-full px-3 py-1.5 text-xs font-semibold", only === k ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-600")}>
              {k === "all" ? "All" : k === "uncounted" ? "Not counted" : "Differences"}
            </button>
          ))}
        </div>
        {!rows.length ? <EmptyState title="Nothing to show" text={all.length ? "No items match the filter." : "No items in this stock-take yet — scan products to add them."} /> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left text-xs text-slate-500">
                <tr><th className="px-4 py-2">Product</th><th className="px-2 py-2">Location</th>
                  {showExpected && <th className="px-2 py-2 text-right">Expected</th>}
                  {showExpected && <th className="px-2 py-2 text-right">Now</th>}
                  <th className="px-2 py-2 text-right">Counted</th>
                  {showExpected && <th className="px-4 py-2 text-right">{isOpen ? "Difference" : "Applied"}</th>}</tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((l) => (
                  <tr key={l.id}>
                    <td className="px-4 py-2"><div className="font-medium" dir="auto">{l.product_name}</div><div className="font-mono text-xs text-slate-500">{l.part_number || l.sku || l.barcode}</div></td>
                    <td className="px-2 py-2 text-slate-600">{l.location_label}</td>
                    {showExpected && <td className="px-2 py-2 text-right tabular-nums">{l.expected}</td>}
                    {showExpected && <td className={clsx("px-2 py-2 text-right tabular-nums", l.current_qty !== l.expected && "text-amber-700")} title={l.current_qty !== l.expected ? "Stock moved since the count started; the difference uses the current quantity." : undefined}>{l.current_qty}</td>}
                    <td className="px-2 py-1.5 text-right">
                      {isOpen && allowed("stock_count.perform")
                        ? <div className="ml-auto w-24"><Input key={`${l.id}:${l.counted}`} type="number" min={0} inputMode="numeric" defaultValue={l.counted ?? ""} className="h-9 text-right"
                            onBlur={(e) => setCounted(l, e.target.value)} onKeyDown={(e) => e.key === "Enter" && (e.target as HTMLInputElement).blur()} aria-label={`Counted ${l.product_name}`} /></div>
                        : <span className="tabular-nums">{l.counted ?? "–"}</span>}
                    </td>
                    {showExpected && (
                      <td className={clsx("px-4 py-2 text-right font-semibold tabular-nums",
                        (isOpen ? l.difference : l.applied_delta) ? ((isOpen ? l.difference : l.applied_delta)! > 0 ? "text-emerald-700" : "text-red-700") : "text-slate-400")}>
                        {(() => { const v = isOpen ? (l.counted === null ? null : l.difference) : l.applied_delta; return v === null ? "–" : v > 0 ? `+${v}` : v; })()}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
