"use client";
import clsx from "clsx";
import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { Card, EmptyState, Input, PageHeader, PageLoader, Select } from "@/components/ui";
import { getSupabase } from "@/lib/supabase/client";
import { toAppError } from "@/lib/errors";
import { fmtDateTime } from "@/lib/format";

interface AuditRow { id: number; actor_name: string | null; action: string; entity: string; entity_id: string | null; summary: string | null; before: unknown; after: unknown; created_at: string }

export default function AuditPage() {
  const [entity, setEntity] = useState("");
  const [q, setQ] = useState(""); const [dq, setDq] = useState("");
  const [page, setPage] = useState(0);
  const [open, setOpen] = useState<number | null>(null);
  useEffect(() => { const t = setTimeout(() => { setDq(q); setPage(0); }, 250); return () => clearTimeout(t); }, [q]);
  const { data, isLoading } = useQuery({
    queryKey: ["audit", entity, dq, page],
    queryFn: async () => {
      let qq = getSupabase().from("audit_log").select("*", { count: "exact" }).order("id", { ascending: false }).range(page * 50, page * 50 + 49);
      if (entity === "stock") qq = qq.like("action", "stock.%");
      else if (entity) qq = qq.eq("entity", entity).not("action", "like", "stock.%");
      if (dq) qq = qq.ilike("summary", `%${dq.replace(/[%_\\]/g, "\\$&")}%`);
      const { data, error, count } = await qq;
      if (error) throw toAppError(error);
      return { rows: data as AuditRow[], count: count ?? 0 };
    },
  });
  return (
    <RequirePermission perm="audit.view">
      <PageHeader title="Audit log" subtitle="Append-only record of every change. Entries cannot be edited or deleted." />
      <div className="mb-3 grid gap-2 sm:grid-cols-[220px_1fr]">
        <Select value={entity} onChange={(e) => { setEntity(e.target.value); setPage(0); }}>
          <option value="">Everything</option><option value="stock">Stock changes</option><option value="products">Products</option>
          <option value="profiles">Users</option><option value="locations">Locations</option><option value="categories">Categories</option>
          <option value="suppliers">Suppliers</option><option value="restock_orders">Restock orders</option><option value="settings">Settings</option>
        </Select>
        <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search (e.g. a name or product)…" />
      </div>
      <Card padded={false}>
        {isLoading || !data ? <PageLoader /> : !data.rows.length ? <EmptyState icon={<ShieldCheck className="size-12" />} title="No entries" /> : (
          <ul className="divide-y divide-slate-100">
            {data.rows.map((r) => (
              <li key={r.id} className="px-4 py-3">
                <button className="w-full text-left" onClick={() => setOpen(open === r.id ? null : r.id)}>
                  <div className="flex items-start justify-between gap-3">
                    <span className="text-sm font-medium" dir="auto">{r.summary}</span>
                    <span className="shrink-0 text-xs text-slate-400">{fmtDateTime(r.created_at)}</span>
                  </div>
                  <div className="mt-0.5 text-xs text-slate-500"><span className={clsx("font-mono", r.action.startsWith("stock") && "text-brand-700")}>{r.action}</span> · {r.entity}</div>
                </button>
                {open === r.id && (
                  <div className="mt-2 grid gap-2 sm:grid-cols-2">
                    <pre className="overflow-x-auto rounded-lg bg-slate-50 p-2 text-xs"><b>Before</b>{"\n"}{JSON.stringify(r.before, null, 2)}</pre>
                    <pre className="overflow-x-auto rounded-lg bg-slate-50 p-2 text-xs"><b>After</b>{"\n"}{JSON.stringify(r.after, null, 2)}</pre>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </Card>
      {data && data.count > 50 && (
        <div className="mt-3 flex justify-end gap-2 text-sm">
          <button disabled={page === 0} onClick={() => setPage(page - 1)} className="rounded-lg border bg-white px-3 py-1.5 font-semibold disabled:opacity-40">Newer</button>
          <button disabled={(page + 1) * 50 >= data.count} onClick={() => setPage(page + 1)} className="rounded-lg border bg-white px-3 py-1.5 font-semibold disabled:opacity-40">Older</button>
        </div>
      )}
    </RequirePermission>
  );
}
