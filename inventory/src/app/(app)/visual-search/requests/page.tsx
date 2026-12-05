"use client";
import clsx from "clsx";
import Link from "next/link";
import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, Check, X } from "lucide-react";
import { toast } from "sonner";
import { ProductImage } from "@/components/ProductImage";
import { Button, Card, EmptyState, ErrorBox, Input, PageHeader, PageLoader } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { closeIdentification } from "@/lib/images";
import { fmtDateTime } from "@/lib/format";
import { useProducts } from "@/lib/queries";
import { getSupabase } from "@/lib/supabase/client";

interface Review {
  id: string; photo_path: string; thumb_path: string; note: string | null; status: "open" | "resolved" | "dismissed";
  candidates: { product_id: string; similarity: number }[]; resolved_product_id: string | null; resolution_note: string | null;
  added_as_reference: boolean; created_by: string | null; created_by_name: string | null; created_at: string; resolved_at: string | null;
}

export default function PhotoRequestsPage() {
  const { allowed } = useAuth();
  const editor = allowed("products.edit");
  const [tab, setTab] = useState<"open" | "closed">("open");
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["vision-reviews", tab],
    queryFn: async () => {
      let q = getSupabase().from("vision_reviews").select("*").order("created_at", { ascending: false }).limit(100);
      q = tab === "open" ? q.eq("status", "open") : q.neq("status", "open");
      const { data, error } = await q;
      if (error) throw error;
      const rows = data as Review[];
      const ids = [...new Set(rows.flatMap((r) => [...r.candidates.map((c) => c.product_id), r.resolved_product_id].filter(Boolean) as string[]))];
      const names: Record<string, { name: string; part_number: string | null }> = {};
      if (ids.length) {
        const { data: ps } = await getSupabase().from("products").select("id, name, part_number").in("id", ids);
        for (const p of ps ?? []) names[p.id] = p;
      }
      return { rows, names };
    },
  });

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader title={editor ? "Photo requests" : "My photo requests"} subtitle="Photos technicians could not match. Identify the product to help them – and add the photo as a reference so it is found next time."
        actions={<Link href="/visual-search" className="inline-flex items-center gap-1 text-sm font-semibold text-brand-700"><Camera className="size-4" /> Search by photo</Link>} />
      <div className="mb-3 flex gap-2">
        {(["open", "closed"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)} className={clsx("rounded-full px-3 py-1.5 text-sm font-semibold ring-1 ring-inset",
            tab === t ? "bg-slate-900 text-white ring-slate-900" : "bg-white text-slate-700 ring-slate-300")}>{t === "open" ? "Open" : "Closed"}</button>
        ))}
      </div>
      {error ? <ErrorBox error={error} onRetry={() => refetch()} /> : isLoading || !data ? <PageLoader /> : data.rows.length === 0 ? (
        <EmptyState title={tab === "open" ? "No open requests" : "Nothing here yet"} />
      ) : (
        <div className="space-y-3">
          {data.rows.map((r) => <RequestCard key={r.id} r={r} names={data.names} editor={editor} />)}
        </div>
      )}
    </div>
  );
}

function RequestCard({ r, names, editor }: { r: Review; names: Record<string, { name: string; part_number: string | null }>; editor: boolean }) {
  const qc = useQueryClient();
  const [pick, setPick] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [addRef, setAddRef] = useState(true);
  const [busy, setBusy] = useState(false);
  const [big, setBig] = useState(false);
  const { data: found = [] } = useProducts({ q, limit: 8 });

  async function close(action: "resolve" | "dismiss") {
    setBusy(true);
    try {
      const res = await closeIdentification(r.id, { action, product_id: pick ?? undefined, add_as_reference: action === "resolve" && addRef });
      toast.success(action === "dismiss" ? "Request closed" : res.added_as_reference ? "Identified – photo added as a reference" : "Identified");
      qc.invalidateQueries({ queryKey: ["vision-reviews"] });
      if (pick) qc.invalidateQueries({ queryKey: ["photos", pick] });
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card>
      <div className="flex flex-col gap-4 sm:flex-row">
        <button type="button" onClick={() => setBig(true)} className="shrink-0" aria-label="Open photo">
          <ProductImage src={r.thumb_path} alt="Photo to identify" className="size-36" />
        </button>
        <div className="min-w-0 flex-1 space-y-2 text-sm">
          <div className="text-slate-500">{r.created_by_name ?? "Someone"} · {fmtDateTime(r.created_at)}</div>
          {r.note && <p className="rounded-lg bg-slate-50 p-2" dir="auto">{r.note}</p>}
          {r.candidates.length > 0 && (
            <div>
              <div className="text-xs font-semibold uppercase text-slate-500">Closest photos found</div>
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {r.candidates.map((c) => names[c.product_id] && (
                  <li key={c.product_id}>
                    <button type="button" disabled={!editor || r.status !== "open"} onClick={() => setPick(c.product_id)}
                      className={clsx("rounded-full px-2.5 py-1 text-xs ring-1 ring-inset", pick === c.product_id ? "bg-brand-600 text-white ring-brand-600" : "bg-white ring-slate-300")}>
                      {names[c.product_id].name} <span className="font-mono">{names[c.product_id].part_number ?? ""}</span> · {c.similarity.toFixed(2)}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {r.status !== "open" ? (
            <div className={r.status === "resolved" ? "text-emerald-700" : "text-slate-600"}>
              {r.status === "resolved" ? <>Identified as <Link className="font-semibold underline" href={`/products/${r.resolved_product_id}`}>{names[r.resolved_product_id ?? ""]?.name ?? "product"}</Link>{r.added_as_reference ? " · photo added as reference" : ""}</> : "Closed without a match"}
              {r.resolved_at && <span className="text-slate-500"> · {fmtDateTime(r.resolved_at)}</span>}
            </div>
          ) : editor ? (
            <div className="space-y-2 border-t border-slate-100 pt-2">
              <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find the product: name, part number, barcode…" type="search" className="h-10" />
              {q && (
                <ul className="max-h-48 overflow-y-auto rounded-lg ring-1 ring-slate-200">
                  {found.map((p) => (
                    <li key={p.id}>
                      <button type="button" onClick={() => setPick(p.id)} className={clsx("flex w-full items-center justify-between px-3 py-2 text-left", pick === p.id ? "bg-brand-50" : "hover:bg-slate-50")}>
                        <span dir="auto">{p.name}</span><span className="font-mono text-xs text-slate-500">{p.part_number ?? p.sku ?? ""}</span>
                      </button>
                    </li>
                  ))}
                  {found.length === 0 && <li className="px-3 py-2 text-slate-500">No products found</li>}
                </ul>
              )}
              <label className="flex items-center gap-2"><input type="checkbox" checked={addRef} onChange={(e) => setAddRef(e.target.checked)} /> Add this photo to the product&apos;s reference photos</label>
              <div className="flex flex-wrap gap-2">
                <Button size="sm" icon={<Check className="size-4" />} disabled={!pick} loading={busy} onClick={() => close("resolve")}>
                  {pick ? `This is ${(found.find((p) => p.id === pick)?.name ?? names[pick]?.name ?? "the selected product").slice(0, 40)}` : "Choose the product"}
                </Button>
                <Button size="sm" variant="ghost" icon={<X className="size-4" />} disabled={busy} onClick={() => close("dismiss")}>Close without match</Button>
              </div>
            </div>
          ) : <div className="text-amber-700">Waiting for a storekeeper</div>}
        </div>
      </div>
      {big && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4" onClick={() => setBig(false)} role="dialog" aria-label="Photo">
          <ProductImage src={r.photo_path} alt="Photo to identify" className="max-h-[85vh] max-w-full object-contain" />
        </div>
      )}
    </Card>
  );
}
