"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";
import { DatabaseBackup, Download } from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { Badge, Button, Card, EmptyState, ErrorBox, PageHeader, PageLoader } from "@/components/ui";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";
import { fmtDateTime } from "@/lib/format";

interface Run { id: number; started_at: string; finished_at: string | null; ok: boolean | null; path: string | null; size_bytes: number | null; row_counts: Record<string, number> | null; error: string | null; triggered_by: string | null }

export default function BackupsPage() {
  return <RequirePermission perm="backups.manage"><Inner /></RequirePermission>;
}

function Inner() {
  const { settings } = useAuth();
  const [busy, setBusy] = useState<string | null>(null);
  const q = useQuery({ queryKey: ["backups"], queryFn: async () => {
    const { data, error } = await getSupabase().from("backup_runs").select("*").order("started_at", { ascending: false }).limit(100);
    if (error) throw toAppError(error); return data as Run[];
  } });
  async function run() {
    setBusy("run");
    try {
      const r = await api<{ ok: boolean; size: number }>("/api/backups/run", { method: "POST" });
      toast.success(`Backup created (${(r.size / 1024).toFixed(0)} KB).`);
    } catch (e) { toast.error(errorMessage(e)); } finally { setBusy(null); q.refetch(); }
  }
  async function download(id: number) {
    setBusy(`d${id}`);
    try { const { url } = await api<{ url: string }>(`/api/backups/download?id=${id}`); window.location.href = url; }
    catch (e) { toast.error(errorMessage(e)); } finally { setBusy(null); }
  }
  const retention = settings?.backup_retention_days ?? 30;
  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <PageHeader title="Backups" subtitle={`A full backup of all inventory data runs every night and is kept for ${retention} days (change in Settings). Files are gzipped JSON in private storage.`}
        actions={<Button onClick={run} loading={busy === "run"} icon={<DatabaseBackup className="size-4" />}>Back up now</Button>} />
      {q.isLoading ? <PageLoader /> : q.error ? <ErrorBox error={q.error} /> : !q.data?.length ? (
        <EmptyState icon={<DatabaseBackup className="size-10" />} title="No backups yet" text="The first nightly backup runs once the scheduler is configured (see README → Backups), or run one now." />
      ) : (
        <Card padded={false}>
          <ul className="divide-y divide-slate-100">
            {q.data.map((r) => {
              const rows = r.row_counts ? Object.values(r.row_counts).reduce((a, b) => a + b, 0) : null;
              return (
                <li key={r.id} className="flex flex-wrap items-center gap-3 px-4 py-3 text-sm">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      {r.ok === null ? <Badge color="blue">running</Badge> : r.ok ? <Badge color="green">ok</Badge> : <Badge color="red">failed</Badge>}
                      <b>{fmtDateTime(r.started_at)}</b>
                      <span className="text-slate-500">{r.triggered_by === "cron" ? "scheduled" : r.triggered_by}</span>
                    </div>
                    <div className="mt-0.5 text-xs text-slate-500">
                      {r.size_bytes != null && `${(r.size_bytes / 1024).toFixed(0)} KB · `}{rows != null && `${rows.toLocaleString()} rows · `}
                      {r.error && <span className={r.ok ? "" : "text-red-700"}>{r.error}</span>}
                    </div>
                  </div>
                  {r.ok && r.path && <Button size="sm" variant="secondary" icon={<Download className="size-4" />} loading={busy === `d${r.id}`} onClick={() => download(r.id)}>Download</Button>}
                </li>
              );
            })}
          </ul>
        </Card>
      )}
    </div>
  );
}
