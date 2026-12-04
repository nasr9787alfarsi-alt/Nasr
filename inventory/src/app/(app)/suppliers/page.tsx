"use client";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Mail, Pencil, Phone, Plus, Trash2, Truck } from "lucide-react";
import { Button, Card, EmptyState, Field, Input, PageHeader, PageLoader, Sheet, Textarea } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { useSuppliers } from "@/lib/queries";
import type { Supplier } from "@/lib/types";

type Edit = Partial<Supplier> & { name: string };

export default function SuppliersPage() {
  const { can, allowed } = useAuth();
  const qc = useQueryClient();
  const { data = [], isLoading } = useSuppliers();
  const [edit, setEdit] = useState<Edit | null>(null);
  const [busy, setBusy] = useState(false);
  const refresh = () => qc.invalidateQueries({ queryKey: ["suppliers"] });

  async function save() {
    if (!edit?.name.trim()) return;
    setBusy(true);
    const payload = { name: edit.name.trim(), contact_name: edit.contact_name || null, phone: edit.phone || null, email: edit.email || null, notes: edit.notes || null };
    const sb = getSupabase();
    const { error } = edit.id ? await sb.from("suppliers").update(payload).eq("id", edit.id) : await sb.from("suppliers").insert(payload);
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    setEdit(null); refresh(); toast.success("Saved");
  }
  async function del(s: Supplier) {
    if (!confirm(`Delete supplier "${s.name}"?`)) return;
    const { error } = await getSupabase().from("suppliers").delete().eq("id", s.id);
    if (error) return toast.error(errorMessage(error));
    refresh();
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader title="Suppliers" actions={allowed("suppliers.manage") && <Button icon={<Plus className="size-4" />} onClick={() => setEdit({ name: "" })}>Add supplier</Button>} />
      <Card padded={false}>
        {isLoading ? <PageLoader /> : data.length === 0 ? <EmptyState icon={<Truck className="size-12" />} title="No suppliers yet" /> : (
          <ul className="divide-y divide-slate-100">
            {data.map((s) => (
              <li key={s.id} className="flex items-start gap-3 px-4 py-3">
                <div className="min-w-0 flex-1">
                  <div className="font-semibold" dir="auto">{s.name}</div>
                  <div className="flex flex-wrap gap-x-4 text-sm text-slate-500">
                    {s.contact_name && <span>{s.contact_name}</span>}
                    {s.phone && <a href={`tel:${s.phone}`} className="inline-flex items-center gap-1"><Phone className="size-3" />{s.phone}</a>}
                    {s.email && <a href={`mailto:${s.email}`} className="inline-flex items-center gap-1"><Mail className="size-3" />{s.email}</a>}
                  </div>
                </div>
                {allowed("suppliers.manage") && <button className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" onClick={() => setEdit({ ...s })} aria-label="Edit"><Pencil className="size-4" /></button>}
                {can("admin") && <button className="rounded-lg p-2 text-red-500 hover:bg-red-50" onClick={() => del(s)} aria-label="Delete"><Trash2 className="size-4" /></button>}
              </li>
            ))}
          </ul>
        )}
      </Card>
      <Sheet open={!!edit} onClose={() => setEdit(null)} title={edit?.id ? "Edit supplier" : "New supplier"}
        footer={<Button block size="lg" loading={busy} onClick={save} disabled={!edit?.name.trim()}>Save</Button>}>
        {edit && (
          <div className="space-y-3">
            <Field label="Name" required><Input autoFocus value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} /></Field>
            <Field label="Contact person"><Input value={edit.contact_name ?? ""} onChange={(e) => setEdit({ ...edit, contact_name: e.target.value })} /></Field>
            <Field label="Phone"><Input type="tel" value={edit.phone ?? ""} onChange={(e) => setEdit({ ...edit, phone: e.target.value })} /></Field>
            <Field label="Email"><Input type="email" value={edit.email ?? ""} onChange={(e) => setEdit({ ...edit, email: e.target.value })} /></Field>
            <Field label="Notes"><Textarea value={edit.notes ?? ""} onChange={(e) => setEdit({ ...edit, notes: e.target.value })} /></Field>
          </div>
        )}
      </Sheet>
    </div>
  );
}
