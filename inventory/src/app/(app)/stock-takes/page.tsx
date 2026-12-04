"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import { ChevronRight, ClipboardCheck, Plus } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { LocationSelect } from "@/components/LocationSelect";
import { Badge, Button, Card, EmptyState, ErrorBox, Field, Input, PageHeader, PageLoader, Select, Sheet } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";
import { fmtDateTime } from "@/lib/format";
import { useCategories, useLocations } from "@/lib/queries";
import type { StockCount } from "@/lib/types";

export default function StockTakesPage() {
  return <RequirePermission perm={["stock_count.perform", "stock_count.manage"]}><Inner /></RequirePermission>;
}

const countStatusColor = { open: "blue", applied: "green", cancelled: "slate" } as const;

function Inner() {
  const router = useRouter();
  const { allowed } = useAuth();
  const { data: locations } = useLocations();
  const { data: categories } = useCategories();
  const [open, setOpen] = useState(false);
  const [f, setF] = useState({ location: "", category: "", notes: "", blind: true });
  const [busy, setBusy] = useState(false);
  const q = useQuery({ queryKey: ["stock-counts"], queryFn: async () => {
    const { data, error } = await getSupabase().from("stock_counts").select("*").order("created_at", { ascending: false }).limit(100);
    if (error) throw toAppError(error); return data as StockCount[];
  } });
  const loc = (id: string | null) => (id ? locations?.find((l) => l.id === id)?.path ?? "—" : "All locations");
  const cat = (id: string | null) => (id ? categories?.find((c) => c.id === id)?.name ?? "—" : "All categories");

  async function create() {
    setBusy(true);
    const { data, error } = await getSupabase().rpc("stock_count_create", {
      p_location_id: f.location || null, p_category_id: f.category || null, p_notes: f.notes.trim() || null, p_blind: f.blind });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    router.push(`/stock-takes/${data}`);
  }

  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <PageHeader title="Stock-takes" subtitle="Count what is physically on the shelf, review the differences, then post them as adjustments."
        actions={allowed("stock_count.manage") && <Button icon={<Plus className="size-4" />} onClick={() => setOpen(true)}>New stock-take</Button>} />
      {q.isLoading ? <PageLoader /> : q.error ? <ErrorBox error={q.error} /> : !q.data?.length ? (
        <EmptyState icon={<ClipboardCheck className="size-10" />} title="No stock-takes yet" text="Start one for a location or category, then scan or type the counts." />
      ) : (
        <Card padded={false}>
          <ul className="divide-y divide-slate-100">
            {q.data.map((c) => (
              <li key={c.id}>
                <Link href={`/stock-takes/${c.id}`} className="flex items-center gap-3 px-4 py-3 hover:bg-slate-50">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2"><b>{c.reference}</b><Badge color={countStatusColor[c.status]}>{c.status}</Badge>{c.blind && c.status === "open" && <Badge>blind</Badge>}</div>
                    <div className="text-sm text-slate-500">{loc(c.location_id)} · {cat(c.category_id)} · started {fmtDateTime(c.created_at)}</div>
                    {c.notes && <div className="truncate text-sm text-slate-600">{c.notes}</div>}
                  </div>
                  <ChevronRight className="size-4 text-slate-400" />
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      )}
      <Sheet open={open} onClose={() => setOpen(false)} title="New stock-take" footer={<Button block loading={busy} onClick={create}>Start stock-take</Button>}>
        <div className="space-y-4">
          <Field label="Location" hint="Only stock at this location (and below it) is listed. Leave empty for everything.">
            <LocationSelect value={f.location || null} onChange={(v) => setF({ ...f, location: v ?? "" })} emptyLabel="— All locations —" />
          </Field>
          <Field label="Category">
            <Select value={f.category} onChange={(e) => setF({ ...f, category: e.target.value })}>
              <option value="">— All categories —</option>
              {categories?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </Select>
          </Field>
          <Field label="Notes"><Input value={f.notes} onChange={(e) => setF({ ...f, notes: e.target.value })} placeholder="e.g. Month-end count, aisle 3" /></Field>
          <label className="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
            <input type="checkbox" className="mt-1" checked={f.blind} onChange={(e) => setF({ ...f, blind: e.target.checked })} />
            <span><b className="text-sm">Blind count</b><span className="block text-xs text-slate-500">Counters do not see the expected quantity (more accurate counts). Managers still see it when reviewing.</span></span>
          </label>
        </div>
      </Sheet>
    </div>
  );
}
