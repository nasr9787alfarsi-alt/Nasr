"use client";
import clsx from "clsx";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { KeyRound, Plus, Store as StoreIcon, UserCheck, UserX } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { useStores } from "@/lib/stores";
import { RequireRole } from "@/components/AppShell";
import { Badge, Button, Card, Field, Input, PageHeader, PageLoader, Select, Sheet } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { fmtDate } from "@/lib/format";
import { useProfiles } from "@/lib/queries";
import type { Profile, Role } from "@/lib/types";

const ROLE_COLOR = { admin: "violet", manager: "blue", employee: "slate" } as const;

export default function UsersPage() {
  const { profile: me, can } = useAuth();
  const qc = useQueryClient();
  const { data = [], isLoading } = useProfiles();
  const [creating, setCreating] = useState(false);
  const [pw, setPw] = useState<Profile | null>(null);
  const [storesFor, setStoresFor] = useState<Profile | null>(null);
  const { data: stores = [] } = useStores();
  const { data: assignments = [], refetch: refetchAssign } = useQuery({ queryKey: ["user-stores"], queryFn: async () => {
    const { data, error } = await getSupabase().from("user_stores").select("user_id, store_id");
    if (error) throw error; return data as { user_id: string; store_id: string }[];
  } });
  const storeNames = (u: Profile) => (u.role === "admin" || u.all_stores ? "All stores"
    : assignments.filter((a) => a.user_id === u.id).map((a) => stores.find((s) => s.id === a.store_id)?.name).filter(Boolean).join(", ") || "No store");
  const refresh = () => qc.invalidateQueries({ queryKey: ["profiles"] });

  const canManage = (u: Profile) => u.id !== me?.id && (can("admin") || u.role === "employee");

  async function update(u: Profile, patch: Partial<Pick<Profile, "role" | "active" | "name">>) {
    const { error } = await getSupabase().from("profiles").update(patch).eq("id", u.id);
    if (error) return toast.error(errorMessage(error));
    toast.success("Updated"); refresh();
  }

  const pending = data.filter((u) => !u.active);
  return (
    <RequireRole min="manager">
      <PageHeader title="Users & permissions" subtitle="Admin: everything · Manager: inventory, products, reports (not admins) · Employee: scan, add/remove stock, view"
        actions={<Button icon={<Plus className="size-4" />} onClick={() => setCreating(true)}>Add user</Button>} />
      {pending.length > 0 && <p className="mb-3 rounded-xl bg-amber-50 p-3 text-sm text-amber-900"><b>{pending.length}</b> account{pending.length > 1 ? "s" : ""} waiting for approval.</p>}
      <Card padded={false}>
        {isLoading ? <PageLoader /> : (
          <ul className="divide-y divide-slate-100">
            {data.map((u) => (
              <li key={u.id} className={clsx("flex flex-wrap items-center gap-3 px-4 py-3", !u.active && "bg-amber-50/50")}>
                <div className="min-w-48 flex-1">
                  <div className="font-semibold">{u.name || "—"} {u.id === me?.id && <span className="text-xs text-slate-400">(you)</span>}</div>
                  <div className="text-sm text-slate-500">{u.email} · joined {fmtDate(u.created_at)}</div>
                  <div className={clsx("mt-0.5 flex items-center gap-1 text-xs font-semibold", storeNames(u) === "No store" ? "text-amber-700" : "text-slate-600")}>
                    <StoreIcon className="size-3.5" />{storeNames(u)}
                  </div>
                </div>
                {can("admin") && canManage(u) ? (
                  <Select value={u.role} onChange={(e) => update(u, { role: e.target.value as Role })} className="h-9 w-32 text-sm">
                    <option value="employee">Employee</option><option value="manager">Manager</option><option value="admin">Admin</option>
                  </Select>
                ) : <Badge color={ROLE_COLOR[u.role]} className="capitalize">{u.role}</Badge>}
                {u.active ? <Badge color="green">Active</Badge> : <Badge color="amber">Pending / inactive</Badge>}
                {canManage(u) && (
                  <div className="flex gap-1">
                    {u.active
                      ? <Button size="sm" variant="ghost" icon={<UserX className="size-4" />} onClick={() => update(u, { active: false })}>Deactivate</Button>
                      : <Button size="sm" variant="success" icon={<UserCheck className="size-4" />} onClick={() => update(u, { active: true })}>Approve</Button>}
                    {u.role !== "admin" && <Button size="sm" variant="ghost" icon={<StoreIcon className="size-4" />} onClick={() => setStoresFor(u)}>Stores</Button>}
                    <Button size="sm" variant="ghost" icon={<KeyRound className="size-4" />} onClick={() => setPw(u)} aria-label="Reset password" />
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </Card>
      <CreateUser open={creating} onClose={() => setCreating(false)} onDone={refresh} isAdmin={can("admin")} />
      <ResetPassword user={pw} onClose={() => setPw(null)} />
      {storesFor && <StoreAccess user={storesFor} isAdmin={can("admin")} current={assignments.filter((a) => a.user_id === storesFor.id).map((a) => a.store_id)}
        onClose={() => setStoresFor(null)} onDone={() => { refresh(); refetchAssign(); }} />}
    </RequireRole>
  );
}

async function callApi(body: Record<string, unknown>) {
  const res = await fetch("/api/users", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.error ?? `Request failed (${res.status})`);
  return json;
}

function CreateUser({ open, onClose, onDone, isAdmin }: { open: boolean; onClose: () => void; onDone: () => void; isAdmin: boolean }) {
  const [f, setF] = useState({ name: "", email: "", password: "", role: "employee" as Role });
  const [busy, setBusy] = useState(false);
  async function submit() {
    setBusy(true);
    try {
      await callApi({ action: "create", ...f });
      toast.success("User created — share the email and password with them.");
      setF({ name: "", email: "", password: "", role: "employee" }); onDone(); onClose();
    } catch (e) { toast.error(errorMessage(e)); } finally { setBusy(false); }
  }
  return (
    <Sheet open={open} onClose={onClose} title="Add user" footer={<Button block size="lg" loading={busy} onClick={submit} disabled={!f.email || f.password.length < 8}>Create user</Button>}>
      <div className="space-y-3">
        <Field label="Full name"><Input value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></Field>
        <Field label="Email" required><Input type="email" value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></Field>
        <Field label="Temporary password" required hint="At least 8 characters"><Input value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} autoComplete="new-password" /></Field>
        <Field label="Role">
          <Select value={f.role} onChange={(e) => setF({ ...f, role: e.target.value as Role })}>
            <option value="employee">Employee</option>
            {isAdmin && <><option value="manager">Manager</option><option value="admin">Admin</option></>}
          </Select>
        </Field>
        <p className="text-xs text-slate-500">Alternative: staff can create their own account on the sign-up page, then you approve them here.</p>
      </div>
    </Sheet>
  );
}

function ResetPassword({ user, onClose }: { user: Profile | null; onClose: () => void }) {
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit() {
    setBusy(true);
    try { await callApi({ action: "reset_password", userId: user!.id, password }); toast.success("Password changed"); setPassword(""); onClose(); }
    catch (e) { toast.error(errorMessage(e)); } finally { setBusy(false); }
  }
  return (
    <Sheet open={!!user} onClose={onClose} title={`Reset password — ${user?.name || user?.email}`}
      footer={<Button block size="lg" loading={busy} onClick={submit} disabled={password.length < 8}>Set password</Button>}>
      <Field label="New password" hint="At least 8 characters"><Input value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" /></Field>
    </Sheet>
  );
}

/** Which stores a user may add/remove/transfer stock in (they can always SEE every store). */
function StoreAccess({ user, current, isAdmin, onClose, onDone }: { user: Profile; current: string[]; isAdmin: boolean; onClose: () => void; onDone: () => void }) {
  const { data: stores = [] } = useStores();
  const [all, setAll] = useState(!!user.all_stores);
  const [sel, setSel] = useState<Set<string>>(new Set(current));
  const [busy, setBusy] = useState(false);
  async function save() {
    setBusy(true);
    const { error } = await getSupabase().rpc("set_user_stores", { p_user_id: user.id, p_all_stores: all, p_store_ids: [...sel] });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    toast.success("Store access saved"); onDone(); onClose();
  }
  return (
    <Sheet open onClose={onClose} title={`Stores — ${user.name || user.email}`} footer={<Button block size="lg" loading={busy} onClick={save}>Save</Button>}>
      <p className="mb-3 text-sm text-slate-600">Everyone can <b>see</b> stock in all stores. Stock can only be <b>added, removed or transferred</b> in the stores ticked here.</p>
      {isAdmin && (
        <label className="mb-3 flex items-start gap-3 rounded-xl border border-slate-200 p-3">
          <input type="checkbox" className="mt-1" aria-label="All stores" checked={all} onChange={(e) => setAll(e.target.checked)} />
          <span><b className="text-sm">All stores</b><span className="block text-xs text-slate-500">For supervisors. Includes stores created later.</span></span>
        </label>
      )}
      <div className="space-y-2">
        {stores.map((s) => (
          <label key={s.id} className={clsx("flex items-center gap-3 rounded-xl border border-slate-200 p-3", all && "opacity-50")}>
            <input type="checkbox" disabled={all} checked={all || sel.has(s.id)} aria-label={`Store ${s.name}`}
              onChange={(e) => { const n = new Set(sel); if (e.target.checked) n.add(s.id); else n.delete(s.id); setSel(n); }} />
            <span className="font-semibold">{s.name}</span>
          </label>
        ))}
        {!stores.length && <p className="text-sm text-slate-500">No stores yet. A store is a top-level location (Locations page).</p>}
      </div>
    </Sheet>
  );
}
