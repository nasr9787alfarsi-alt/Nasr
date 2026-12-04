"use client";
import clsx from "clsx";
import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import {
  AlertTriangle, CheckCircle2, Download, ExternalLink, FileSpreadsheet, Link2, Link2Off, RefreshCw, RotateCcw, Wrench, XCircle,
} from "lucide-react";
import { RequirePermission } from "@/components/AppShell";
import { useAuth } from "@/lib/auth";
import { Badge, Button, Card, EmptyState, ErrorBox, Field, Input, PageHeader, PageLoader, Select, Sheet } from "@/components/ui";
import { api } from "@/lib/api";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";
import { fmtDateTime } from "@/lib/format";
import { useProfiles } from "@/lib/queries";
import type { ExcelStatus } from "@/lib/types";

interface ExcelTx { id: string; kind: string; status: string; message: string | null; raw: Record<string, unknown>; submitted_by: string | null; reference: string | null; attempts: number; created_at: string; processed_at: string | null; written_back_at: string | null }
interface ExcelIssue { id: number; kind: string; severity: string; message: string; product_id: string | null; created_at: string; details: unknown }
interface ExcelRun { id: number; trigger: string; started_at: string; finished_at: string | null; ok: boolean | null; error: string | null; stats: Record<string, number> | null }

const sb = () => getSupabase();
const ago = (iso: string | null) => {
  if (!iso) return "never";
  const s = Math.round((Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return `${s}s ago`;
  if (s < 3600) return `${Math.round(s / 60)} min ago`;
  if (s < 86400) return `${Math.round(s / 3600)} h ago`;
  return fmtDateTime(iso);
};

export default function ExcelPage() {
  return <RequirePermission perm="excel.manage"><Suspense fallback={<PageLoader />}><ExcelInner /></Suspense></RequirePermission>;
}

function ExcelInner() {
  const qc = useQueryClient();
  const params = useSearchParams();
  const [busy, setBusy] = useState<string | null>(null);
  const [tab, setTab] = useState<"rejected" | "issues" | "recent" | "runs">("issues");
  const [setupOpen, setSetupOpen] = useState(false);
  const [path, setPath] = useState("Inventory/Inventory Report.xlsx");

  useEffect(() => {
    if (params.get("connected")) toast.success("Microsoft account connected.");
    const e = params.get("error");
    if (e) toast.error(e === "not_configured" ? "Microsoft app credentials are missing on the server (MS_CLIENT_ID / MS_CLIENT_SECRET / EXCEL_TOKEN_ENCRYPTION_KEY)." : `Microsoft sign-in failed: ${e}`);
  }, [params]);

  const status = useQuery({ queryKey: ["excel-status"], refetchInterval: 10_000,
    queryFn: async () => { const { data, error } = await sb().rpc("excel_status"); if (error) throw toAppError(error); return data as ExcelStatus; } });
  const refresh = () => { for (const k of ["excel-status", "excel-tx", "excel-issues", "excel-runs"]) qc.invalidateQueries({ queryKey: [k] }); };

  async function act(name: string, fn: () => Promise<unknown>, ok?: string) {
    setBusy(name);
    try { await fn(); if (ok) toast.success(ok); } catch (e) { toast.error(errorMessage(e)); } finally { setBusy(null); refresh(); }
  }
  const syncNow = () => act("sync", async () => {
    const r = await api<{ ok?: boolean; skipped?: string; error?: string; stats?: Record<string, number> }>("/api/excel/sync", { method: "POST" });
    if (r.skipped === "busy") toast.info("A sync is already running — it will pick up your changes.");
    else if (r.skipped) toast.info(`Sync skipped: ${r.skipped}`);
    else if (r.ok) toast.success(`Synced: ${r.stats?.history_appended ?? 0} new movements and ${r.stats?.pushed ?? 0} items updated in Excel.`);
  });

  if (status.isLoading) return <PageLoader />;
  if (status.error) return <ErrorBox error={status.error} onRetry={() => status.refetch()} />;
  const s = status.data!;
  const healthy = s.enabled && !s.last_error && !!s.last_success_at;

  return (
    <div className="space-y-4">
      <PageHeader title="Excel workbook" subtitle="Read-only report workbook in SharePoint / OneDrive, updated automatically from the app. Stock is changed only in the app; the database is the source of truth."
        actions={s.connected && <Button onClick={syncNow} loading={busy === "sync"} icon={<RefreshCw className="size-4" />}>Sync now</Button>} />

      {/* Status */}
      <Card>
        <div className="flex flex-wrap items-start gap-4">
          <div className={clsx("flex size-12 items-center justify-center rounded-2xl", !s.connected ? "bg-slate-100 text-slate-500" : healthy ? "bg-emerald-100 text-emerald-700" : s.last_error ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-700")}>
            <FileSpreadsheet className="size-6" />
          </div>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-bold">{s.workbook_name ?? "No workbook connected"}</h2>
              {s.connected && (s.enabled ? <Badge color="green">Sync on</Badge> : <Badge color="slate">Sync paused</Badge>)}
              {s.syncing && <Badge color="blue">Syncing…</Badge>}
            </div>
            <div className="mt-1 text-sm text-slate-600">
              {s.account ? <>Microsoft account: <b>{s.account}</b> · </> : null}
              Auth: {s.auth_mode ?? "not connected"}
              {s.web_url && <> · <a href={s.web_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-semibold text-brand-600">Open in Excel <ExternalLink className="size-3.5" /></a></>}
            </div>
            {s.connected && (
              <div className="mt-2 text-sm">
                Last successful sync: <b>{ago(s.last_success_at)}</b>
                {s.next_attempt_at && new Date(s.next_attempt_at) > new Date() && <> · next retry {ago(s.next_attempt_at).replace(" ago", "")}</>}
              </div>
            )}
            {s.last_error && (
              <div className="mt-3 flex gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
                <XCircle className="mt-0.5 size-4 shrink-0" />
                <div><b>Sync failing</b> ({s.consecutive_failures}× since {fmtDateTime(s.last_error_at!)}): {s.last_error}
                  <div className="mt-1 text-xs text-red-700">Nothing is lost: the app keeps working, and the workbook catches up automatically (history, quantities, reports) once the problem is fixed.</div></div>
              </div>
            )}
          </div>
        </div>
        {s.connected && (
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Mini label="Movements in Excel history" value={s.history_rows} />
            <Mini label="Movements not yet in Excel" value={s.history_behind} tone={s.history_behind ? "amber" : undefined} />
            <Mini label="Items waiting to update" value={s.products_to_push + s.awaiting_writeback} tone={s.products_to_push + s.awaiting_writeback ? "amber" : undefined} />
            <Mini label="Open issues" value={s.open_issues} tone={s.open_issues ? "amber" : undefined} />
            {s.inbox_enabled && <>
              <Mini label="Excel rows applied (24 h)" value={s.applied_24h} />
              <Mini label="Excel rows rejected (24 h)" value={s.rejected_24h} tone={s.rejected_24h ? "red" : undefined} />
            </>}
          </div>
        )}
      </Card>

      {/* Connection & setup */}
      <Card title="Connection">
        <div className="space-y-3 text-sm">
          {s.auth_mode !== "app" && (
            <div className="flex flex-wrap items-center gap-2">
              {s.has_refresh_token
                ? <><CheckCircle2 className="size-4 text-emerald-600" /> Signed in to Microsoft{s.account ? ` as ${s.account}` : ""}.</>
                : <><AlertTriangle className="size-4 text-amber-600" /> Not signed in to Microsoft.</>}
              <a href="/api/excel/connect" className="ml-auto"><Button size="sm" variant="secondary" icon={<Link2 className="size-4" />}>{s.has_refresh_token ? "Reconnect" : "Connect Microsoft account"}</Button></a>
            </div>
          )}
          <div className="flex flex-wrap gap-2">
            <Button size="sm" variant={s.connected ? "secondary" : "primary"} icon={<FileSpreadsheet className="size-4" />} onClick={() => setSetupOpen(true)}>
              {s.connected ? "Create a new workbook" : "Create report workbook"}
            </Button>
            <Button size="sm" variant="secondary" icon={<Download className="size-4" />} onClick={() => act("tpl", async () => {
              const { data } = await sb().auth.getSession();
              const res = await fetch("/api/excel/template", { headers: { Authorization: `Bearer ${data.session?.access_token}` } });
              if (!res.ok) throw new Error((await res.json().catch(() => ({}))).error ?? "Download failed");
              const url = URL.createObjectURL(await res.blob());
              const a = document.createElement("a"); a.href = url; a.download = "Inventory Report Template.xlsx"; a.click(); URL.revokeObjectURL(url);
            })} loading={busy === "tpl"}>Download template</Button>
            {s.connected && (
              <>
                <Button size="sm" variant="secondary" icon={<Wrench className="size-4" />} loading={busy === "rebuild"}
                  onClick={() => confirm("Rewrite every row of the Inventory sheet from the database? Transactions are not affected.") &&
                    act("rebuild", () => api("/api/excel/rebuild", { method: "POST" }), "Inventory sheet rebuilt.")}>Repair Inventory sheet</Button>
                <Button size="sm" variant="ghost" icon={<Link2Off className="size-4" />} loading={busy === "disc"}
                  onClick={() => confirm("Stop syncing and forget the Microsoft sign-in? The workbook is not deleted.") &&
                    act("disc", () => api("/api/excel/disconnect", { method: "POST" }), "Disconnected.")}>Disconnect</Button>
              </>
            )}
          </div>
        </div>
      </Card>

      {s.connected && <SettingsCard s={s} onSaved={refresh} />}

      {s.connected && (
        <Card padded={false}>
          <div className="flex gap-1 overflow-x-auto border-b border-slate-200 px-3 pt-3">
            {(s.inbox_enabled ? [["rejected", `Rejected rows`], ["issues", `Issues (${s.open_issues})`], ["recent", "Recent rows"], ["runs", "Sync log"]] as const
              : [["issues", `Issues (${s.open_issues})`], ["runs", "Sync log"]] as const).map(([k, l]) => (
              <button key={k} onClick={() => setTab(k)} className={clsx("whitespace-nowrap rounded-t-lg px-3 py-2 text-sm font-semibold", tab === k ? "border-b-2 border-brand-600 text-brand-700" : "text-slate-500")}>{l}</button>
            ))}
          </div>
          {tab === "rejected" && <TxList status="rejected" act={act} busy={busy} />}
          {tab === "recent" && <TxList act={act} busy={busy} />}
          {tab === "issues" && <IssueList act={act} />}
          {tab === "runs" && <RunList />}
        </Card>
      )}

      <Sheet open={setupOpen} onClose={() => setSetupOpen(false)} title="Create report workbook"
        footer={<Button block loading={busy === "setup"} onClick={() => act("setup", async () => {
          const r = await api<{ item: { name: string } }>("/api/excel/setup", { method: "POST", json: { path } });
          toast.success(`Created ${r.item.name} and filled it with your inventory.`); setSetupOpen(false);
        })}>Create workbook</Button>}>
        <div className="space-y-3 text-sm">
          <p>A new workbook is created in {s.auth_mode === "app" ? "the configured SharePoint library" : "your OneDrive"} with the Dashboard, Inventory, Stock by Store, Low &amp; Out of Stock, Transaction History and Help sheets, and filled from the database.</p>
          <p className="rounded-xl bg-slate-50 p-3 text-slate-700">Share it with technicians as <b>view only</b> in SharePoint. All stock changes are made in the app.</p>
          {s.connected && <p className="rounded-xl bg-amber-50 p-3 text-amber-800">The current workbook stops updating (it is not deleted). The new one receives the complete history.</p>}
          <Field label="File path" hint="Folder/Name.xlsx — an existing file with that name is kept; a numbered copy is created."><Input value={path} onChange={(e) => setPath(e.target.value)} /></Field>
        </div>
      </Sheet>
    </div>
  );
}

function Mini({ label, value, tone }: { label: string; value: number; tone?: "red" | "amber" }) {
  return (
    <div className="rounded-xl border border-slate-200 p-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className={clsx("text-xl font-bold tabular-nums", tone === "red" && "text-red-700", tone === "amber" && "text-amber-700")}>{value}</div>
    </div>
  );
}

function SettingsCard({ s, onSaved }: { s: ExcelStatus; onSaved: () => void }) {
  const { data: profiles } = useProfiles();
  const { can } = useAuth();
  const [v, setV] = useState({ enabled: s.enabled, settle_seconds: s.settle_seconds, allow_threshold_edits: s.allow_threshold_edits, default_user_id: s.default_user_id ?? "" });
  const [busy, setBusy] = useState(false);
  useEffect(() => setV({ enabled: s.enabled, settle_seconds: s.settle_seconds, allow_threshold_edits: s.allow_threshold_edits, default_user_id: s.default_user_id ?? "" }),
    [s.enabled, s.settle_seconds, s.allow_threshold_edits, s.default_user_id]);
  async function save() {
    setBusy(true);
    const { error } = await sb().rpc("excel_update_settings", { p_settings: v });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    toast.success("Excel settings saved"); onSaved();
  }
  async function setInbox(on: boolean) {
    if (on && !confirm("Turn on Excel input? People with edit access to the workbook could then submit stock changes from Excel (after you also grant “Submit Excel transactions”). Recommended: keep it off — all stock changes in the app.")) return;
    const { error } = await sb().rpc("excel_set_inbox", { p_enabled: on });
    if (error) return toast.error(errorMessage(error));
    toast.success(on ? "Excel input turned on — create a new workbook to get the input sheets." : "Excel input turned off"); onSaved();
  }
  return (
    <Card title="Settings">
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="flex items-start gap-3 rounded-xl border border-slate-200 p-3 sm:col-span-2">
          <input type="checkbox" className="mt-1" checked={v.enabled} onChange={(e) => setV({ ...v, enabled: e.target.checked })} />
          <span><b className="text-sm">Updates enabled</b><span className="block text-xs text-slate-500">Pause to stop writing to the workbook. Everything missed is caught up when you resume.</span></span>
        </label>
        <label className="flex items-start gap-3 rounded-xl border border-slate-200 p-3 sm:col-span-2">
          <input type="checkbox" className="mt-1" checked={v.allow_threshold_edits} onChange={(e) => setV({ ...v, allow_threshold_edits: e.target.checked })} />
          <span><b className="text-sm">Allow editing Minimum / Critical levels in Excel</b><span className="block text-xs text-slate-500">Quantities can never be edited in Excel; typed quantities are restored from the database.</span></span>
        </label>
        {s.inbox_enabled && <>
          <Field label="Wait before processing a new row (seconds)" hint="Gives people time to finish typing a row before it is applied.">
            <Input type="number" min={0} max={600} value={v.settle_seconds} onChange={(e) => setV({ ...v, settle_seconds: Number(e.target.value) })} />
          </Field>
          <Field label="Run Excel rows as (when “Submitted By” is empty)" hint="Rows are applied with this user's permissions. Leave empty to require a valid Submitted By e-mail.">
            <Select value={v.default_user_id} onChange={(e) => setV({ ...v, default_user_id: e.target.value })}>
              <option value="">— require Submitted By —</option>
              {profiles?.filter((p) => p.active).map((p) => <option key={p.id} value={p.id}>{p.name || p.email} ({p.role})</option>)}
            </Select>
          </Field>
        </>}
      </div>
      <Button className="mt-4" loading={busy} onClick={save}>Save settings</Button>
      {can("admin") && (
        <div className="mt-5 flex flex-wrap items-center gap-3 border-t border-slate-100 pt-4 text-sm">
          <div className="min-w-0 flex-1">
            <b>Excel input</b> <Badge color={s.inbox_enabled ? "amber" : "slate"}>{s.inbox_enabled ? "On" : "Off (recommended)"}</Badge>
            <div className="text-xs text-slate-500">Off: stock is changed only in the app; the workbook is a report. Admins only.</div>
          </div>
          <Button size="sm" variant="secondary" onClick={() => setInbox(!s.inbox_enabled)}>{s.inbox_enabled ? "Turn off" : "Turn on"}</Button>
        </div>
      )}
    </Card>
  );
}

function TxList({ status, act, busy }: { status?: string; act: (n: string, f: () => Promise<unknown>, ok?: string) => void; busy: string | null }) {
  const q = useQuery({ queryKey: ["excel-tx", status ?? "all"], refetchInterval: 15_000,
    queryFn: async () => {
      let qq = sb().from("excel_transactions").select("*").order("created_at", { ascending: false }).limit(100);
      if (status) qq = qq.eq("status", status);
      const { data, error } = await qq; if (error) throw toAppError(error); return data as ExcelTx[];
    } });
  if (q.isLoading) return <div className="p-6"><PageLoader /></div>;
  if (q.error) return <div className="p-4"><ErrorBox error={q.error} /></div>;
  if (!q.data?.length) return <EmptyState title={status ? "No rejected rows" : "No rows yet"} text={status ? "Every row submitted from Excel was applied." : undefined} />;
  return (
    <ul className="divide-y divide-slate-100">
      {q.data.map((t) => {
        const r = t.raw as Record<string, string>;
        return (
          <li key={t.id} className="flex flex-wrap items-start gap-3 px-4 py-3 text-sm">
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <Badge color={t.status === "applied" ? "green" : t.status === "rejected" ? "red" : "amber"}>{t.status}</Badge>
                <span className="font-semibold">{t.kind === "stock" ? `${r.type ?? ""} ${r.quantity ?? ""} × ${r.code ?? ""}` : `New product: ${r.name ?? ""}`}</span>
                {t.reference && <span className="text-slate-500">ref {t.reference}</span>}
              </div>
              {t.message && <div className={clsx("mt-0.5", t.status === "rejected" ? "text-red-700" : "text-slate-600")}>{t.message}</div>}
              <div className="mt-0.5 text-xs text-slate-500">
                {fmtDateTime(t.created_at)}{t.submitted_by && ` · by ${t.submitted_by}`} · ID {t.id.slice(0, 8)}
                {!t.written_back_at && t.status !== "pending" && " · result not yet written to Excel"}
              </div>
            </div>
            {t.status === "rejected" && (
              <Button size="sm" variant="secondary" icon={<RotateCcw className="size-4" />} loading={busy === t.id}
                onClick={() => act(t.id, async () => { const { error } = await sb().rpc("excel_retry", { p_id: t.id }); if (error) throw toAppError(error); },
                  "Queued for retry. Fix the row in Excel first if it was invalid — the current row values are used.")}>Retry</Button>
            )}
          </li>
        );
      })}
    </ul>
  );
}

function IssueList({ act }: { act: (n: string, f: () => Promise<unknown>, ok?: string) => void }) {
  const q = useQuery({ queryKey: ["excel-issues"], refetchInterval: 15_000,
    queryFn: async () => {
      const { data, error } = await sb().from("excel_issues").select("*").is("resolved_at", null).order("created_at", { ascending: false }).limit(200);
      if (error) throw toAppError(error); return data as ExcelIssue[];
    } });
  if (q.isLoading) return <div className="p-6"><PageLoader /></div>;
  if (!q.data?.length) return <EmptyState title="No open issues" />;
  return (
    <ul className="divide-y divide-slate-100">
      {q.data.map((i) => (
        <li key={i.id} className="flex items-start gap-3 px-4 py-3 text-sm">
          <AlertTriangle className={clsx("mt-0.5 size-4 shrink-0", i.severity === "error" ? "text-red-600" : "text-amber-600")} />
          <div className="min-w-0 flex-1">
            <div>{i.message}</div>
            <div className="text-xs text-slate-500">{i.kind} · {fmtDateTime(i.created_at)}</div>
          </div>
          <Button size="sm" variant="ghost" onClick={() => act(`i${i.id}`, async () => { const { error } = await sb().rpc("excel_resolve_issue", { p_id: i.id }); if (error) throw toAppError(error); })}>Dismiss</Button>
        </li>
      ))}
    </ul>
  );
}

function RunList() {
  const q = useQuery({ queryKey: ["excel-runs"], refetchInterval: 15_000,
    queryFn: async () => {
      const { data, error } = await sb().from("excel_sync_runs").select("*").order("started_at", { ascending: false }).limit(50);
      if (error) throw toAppError(error); return data as ExcelRun[];
    } });
  if (q.isLoading) return <div className="p-6"><PageLoader /></div>;
  if (!q.data?.length) return <EmptyState title="No sync runs yet" />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 text-left text-xs text-slate-500">
          <tr><th className="px-4 py-2">Started</th><th className="px-2 py-2">Trigger</th><th className="px-2 py-2">Result</th><th className="px-2 py-2 text-right">New movements</th><th className="px-2 py-2 text-right">Repaired</th><th className="px-2 py-2 text-right">Rows written</th><th className="px-4 py-2 text-right">Time</th></tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {q.data.map((r) => (
            <tr key={r.id}>
              <td className="whitespace-nowrap px-4 py-2">{fmtDateTime(r.started_at)}</td>
              <td className="px-2 py-2">{r.trigger}</td>
              <td className="px-2 py-2">{r.ok === null ? <Badge color="blue">running</Badge> : r.ok ? <Badge color="green">ok</Badge> : <span title={r.error ?? ""}><Badge color="red">failed</Badge></span>}</td>
              <td className="px-2 py-2 text-right tabular-nums">{r.stats?.history_appended ?? "–"}</td>
              <td className="px-2 py-2 text-right tabular-nums">{r.stats?.history_repaired ?? "–"}</td>
              <td className="px-2 py-2 text-right tabular-nums">{r.stats ? (r.stats.pushed ?? 0) + (r.stats.added_rows ?? 0) + (r.stats.reports_written ?? 0) + (r.stats.status_written ?? 0) : "–"}</td>
              <td className="px-4 py-2 text-right tabular-nums">{r.stats?.duration_ms != null ? `${(r.stats.duration_ms / 1000).toFixed(1)} s` : "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
