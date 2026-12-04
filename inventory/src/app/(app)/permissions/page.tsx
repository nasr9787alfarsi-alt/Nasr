"use client";
import { useEffect, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import { RequireRole } from "@/components/AppShell";
import { Button, Card, ErrorBox, PageHeader, PageLoader } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage, toAppError } from "@/lib/errors";

interface Def { key: string; label: string; description: string | null; sort_order: number }
interface RP { role: "manager" | "employee"; permission: string; allowed: boolean }
const ROLES = ["manager", "employee"] as const;
const k = (role: string, perm: string) => `${role}:${perm}`;

export default function PermissionsPage() {
  return <RequireRole min="admin"><Inner /></RequireRole>;
}

function Inner() {
  const { refresh } = useAuth();
  const q = useQuery({ queryKey: ["permissions-matrix"], queryFn: async () => {
    const sb = getSupabase();
    const [d, r] = await Promise.all([sb.from("permission_defs").select("*").order("sort_order"), sb.from("role_permissions").select("role, permission, allowed")]);
    if (d.error) throw toAppError(d.error); if (r.error) throw toAppError(r.error);
    return { defs: d.data as Def[], rows: r.data as RP[] };
  } });
  const original = useMemo(() => new Map((q.data?.rows ?? []).map((r) => [k(r.role, r.permission), r.allowed])), [q.data]);
  const [m, setM] = useState<Map<string, boolean>>(new Map());
  const [busy, setBusy] = useState(false);
  useEffect(() => setM(new Map(original)), [original]);
  const changes = [...m].filter(([key, v]) => original.get(key) !== v);

  async function save() {
    setBusy(true);
    const { error } = await getSupabase().rpc("set_role_permissions", {
      p_changes: changes.map(([key, allowed]) => { const [role, permission] = key.split(":"); return { role, permission, allowed }; }) });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    toast.success(`Saved ${changes.length} change${changes.length === 1 ? "" : "s"}. Users get the new permissions on their next page load.`);
    q.refetch(); refresh();
  }

  if (q.isLoading) return <PageLoader />;
  if (q.error) return <ErrorBox error={q.error} onRetry={() => q.refetch()} />;
  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <PageHeader title="Roles & permissions" subtitle="Admins always have every permission. Every change is enforced by the database and recorded in the audit log." />
      <Card padded={false}>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500">
              <tr><th className="px-4 py-2">Permission</th><th className="px-3 py-2 text-center">Admin</th>{ROLES.map((r) => <th key={r} className="px-3 py-2 text-center capitalize">{r}</th>)}</tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {q.data!.defs.map((d) => (
                <tr key={d.key}>
                  <td className="px-4 py-2.5"><div className="font-medium">{d.label}</div>{d.description && <div className="text-xs text-slate-500">{d.description}</div>}</td>
                  <td className="px-3 text-center"><input type="checkbox" checked disabled aria-label={`${d.label} admin`} /></td>
                  {ROLES.map((r) => (
                    <td key={r} className="px-3 text-center">
                      <input type="checkbox" className="size-4" aria-label={`${d.label} ${r}`} checked={!!m.get(k(r, d.key))}
                        onChange={(e) => setM(new Map(m).set(k(r, d.key), e.target.checked))} />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
      <div className="flex gap-2">
        <Button disabled={!changes.length} loading={busy} onClick={save}>Save {changes.length ? `(${changes.length})` : ""}</Button>
        <Button variant="ghost" disabled={!changes.length} onClick={() => setM(new Map(original))}>Discard</Button>
      </div>
    </div>
  );
}
