"use client";
import clsx from "clsx";
import { useEffect, useMemo, useState } from "react";
import { ArrowLeftRight, Search } from "lucide-react";
import { ExportMenu } from "@/components/ExportMenu";
import { MovementTable } from "@/components/MovementTable";
import { Card, EmptyState, ErrorBox, Input, PageHeader, PageLoader, Select } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { MOVEMENT_LABEL, fmtDate, fmtTime, SOURCE_LABEL } from "@/lib/format";
import { fetchAllMovements, useMovements, useProfiles } from "@/lib/queries";
import type { Movement } from "@/lib/types";

type Range = "today" | "week" | "month" | "all" | "custom";

function rangeBounds(r: Range, from: string, to: string): { from: string | null; to: string | null } {
  const d = new Date(); d.setHours(0, 0, 0, 0);
  if (r === "today") return { from: d.toISOString(), to: null };
  if (r === "week") { const w = new Date(d); w.setDate(d.getDate() - ((d.getDay() + 6) % 7)); return { from: w.toISOString(), to: null }; }
  if (r === "month") return { from: new Date(d.getFullYear(), d.getMonth(), 1).toISOString(), to: null };
  if (r === "custom") {
    const f = from ? new Date(from + "T00:00:00").toISOString() : null;
    const t = to ? new Date(new Date(to + "T00:00:00").getTime() + 86_400_000).toISOString() : null;
    return { from: f, to: t };
  }
  return { from: null, to: null };
}

export default function MovementsPage() {
  const { can, allowed, settings } = useAuth();
  const [range, setRange] = useState<Range>("today");
  const [type, setType] = useState<string | null>(null);
  const [userId, setUserId] = useState<string | null>(null);
  const [source, setSource] = useState<string | null>(null);
  const [from, setFrom] = useState(""); const [to, setTo] = useState("");
  const [q, setQ] = useState(""); const [dq, setDq] = useState("");
  const [page, setPage] = useState(0);
  const { data: users = [] } = useProfiles();
  useEffect(() => { const t = setTimeout(() => { setDq(q); setPage(0); }, 250); return () => clearTimeout(t); }, [q]);

  const bounds = useMemo(() => rangeBounds(range, from, to), [range, from, to]);
  const filters = { ...bounds, type, userId, source, q: dq };
  const { data, isLoading, error, refetch } = useMovements({ ...filters, limit: 50, offset: page * 50 });

  return (
    <div>
      <PageHeader title="Stock movements" subtitle="Every stock change, who made it and when"
        actions={allowed("reports.view") && (
          <ExportMenu<Movement> name="movements" title="Movement Report" subtitle={settings?.company_name}
            load={() => fetchAllMovements(filters)}
            columns={[
              { header: "Date", value: (m) => fmtDate(m.created_at) }, { header: "Time", value: (m) => fmtTime(m.created_at), width: 8 },
              { header: "Product", value: (m) => m.product_name, width: 30 }, { header: "SKU", value: (m) => m.product_sku },
              { header: "Barcode", value: (m) => m.product_barcode, width: 16 }, { header: "Action", value: (m) => MOVEMENT_LABEL[m.type] },
              { header: "Quantity", value: (m) => (m.type === "transfer" ? m.quantity : m.delta), width: 9 },
              { header: "Stock before", value: (m) => m.stock_before, width: 9 }, { header: "Stock after", value: (m) => m.stock_after, width: 9 },
              { header: "From", value: (m) => m.from_location }, { header: "To", value: (m) => m.to_location },
              { header: "User", value: (m) => m.user_name }, { header: "Source", value: (m) => SOURCE_LABEL[m.source ?? "app"], width: 10 },
              { header: "Reference", value: (m) => m.reference }, { header: "Reason", value: (m) => m.reason }, { header: "Notes", value: (m) => m.notes, width: 30 },
            ]} />
        )} />

      <Card className="mb-4">
        <div className="space-y-3">
          <div className="flex flex-wrap gap-2">
            {(["today", "week", "month", "all", "custom"] as Range[]).map((r) => (
              <button key={r} onClick={() => { setRange(r); setPage(0); }}
                className={clsx("rounded-full px-3 py-1.5 text-sm font-semibold ring-1 ring-inset", range === r ? "bg-slate-900 text-white ring-slate-900" : "bg-white text-slate-700 ring-slate-300")}>
                {{ today: "Today", week: "This week", month: "This month", all: "All time", custom: "Custom date" }[r]}
              </button>
            ))}
          </div>
          {range === "custom" && (
            <div className="flex flex-wrap items-center gap-2">
              <Input type="date" value={from} onChange={(e) => setFrom(e.target.value)} className="w-auto" />
              <span className="text-slate-400">to</span>
              <Input type="date" value={to} onChange={(e) => setTo(e.target.value)} className="w-auto" />
            </div>
          )}
          <div className="flex flex-wrap gap-2">
            {[null, "add", "remove", "transfer", "adjust", "receive", "initial"].map((t) => (
              <button key={t ?? "all"} onClick={() => { setType(t); setPage(0); }}
                className={clsx("rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset", type === t ? "bg-brand-600 text-white ring-brand-600" : "bg-white text-slate-600 ring-slate-300")}>
                {t ? MOVEMENT_LABEL[t as keyof typeof MOVEMENT_LABEL] : "ALL ACTIONS"}
              </button>
            ))}
          </div>
          <div className="grid gap-2 sm:grid-cols-[1fr_180px_220px]">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-400" />
              <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Product, barcode, part no., user, reference…" className="pl-9" />
            </div>
            <Select value={source ?? ""} onChange={(e) => { setSource(e.target.value || null); setPage(0); }} aria-label="Source">
              <option value="">All sources</option>
              {Object.entries(SOURCE_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </Select>
            <Select value={userId ?? ""} onChange={(e) => { setUserId(e.target.value || null); setPage(0); }}>
              <option value="">All users</option>
              {users.map((u) => <option key={u.id} value={u.id}>{u.name || u.email}</option>)}
            </Select>
          </div>
        </div>
      </Card>

      <Card>
        {error ? <ErrorBox error={error} onRetry={() => refetch()} /> : isLoading || !data ? <PageLoader /> : data.rows.length === 0 ? (
          <EmptyState icon={<ArrowLeftRight className="size-12" />} title="No movements" text="Nothing matches these filters." />
        ) : (
          <>
            <MovementTable rows={data.rows} />
            <div className="mt-4 flex items-center justify-between text-sm text-slate-500">
              <span>{data.count} movements</span>
              <div className="flex gap-2">
                <button disabled={page === 0} onClick={() => setPage(page - 1)} className="rounded-lg border border-slate-300 px-3 py-1.5 font-semibold disabled:opacity-40">Previous</button>
                <button disabled={(page + 1) * 50 >= data.count} onClick={() => setPage(page + 1)} className="rounded-lg border border-slate-300 px-3 py-1.5 font-semibold disabled:opacity-40">Next</button>
              </div>
            </div>
          </>
        )}
      </Card>
    </div>
  );
}
