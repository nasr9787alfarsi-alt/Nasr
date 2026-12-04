"use client";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Pencil, Plus, Tags, Trash2 } from "lucide-react";
import { Button, Card, EmptyState, Field, Input, PageHeader, PageLoader, Sheet } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { useCategories } from "@/lib/queries";

export default function CategoriesPage() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const { data = [], isLoading } = useCategories();
  const [edit, setEdit] = useState<{ id?: string; name: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const refresh = () => { qc.invalidateQueries({ queryKey: ["categories"] }); qc.invalidateQueries({ queryKey: ["products"] }); };

  async function save() {
    if (!edit?.name.trim()) return;
    setBusy(true);
    const sb = getSupabase();
    const { error } = edit.id ? await sb.from("categories").update({ name: edit.name.trim() }).eq("id", edit.id)
      : await sb.from("categories").insert({ name: edit.name.trim() });
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    setEdit(null); refresh(); toast.success("Saved");
  }
  async function del(id: string, name: string) {
    if (!confirm(`Delete category "${name}"? Products in it become uncategorised.`)) return;
    const { error } = await getSupabase().from("categories").delete().eq("id", id);
    if (error) return toast.error(errorMessage(error));
    refresh(); toast.success("Deleted");
  }

  return (
    <div className="mx-auto max-w-2xl">
      <PageHeader title="Categories" subtitle={can("admin") ? "Admins can add, rename and delete categories." : "Only admins can change categories."}
        actions={can("admin") && <Button icon={<Plus className="size-4" />} onClick={() => setEdit({ name: "" })}>Add category</Button>} />
      <Card padded={false}>
        {isLoading ? <PageLoader /> : data.length === 0 ? <EmptyState icon={<Tags className="size-12" />} title="No categories" /> : (
          <ul className="divide-y divide-slate-100">
            {data.map((c) => (
              <li key={c.id} className="flex items-center gap-3 px-4 py-3">
                <span className="flex-1 font-medium" dir="auto">{c.name}</span>
                {can("admin") && <>
                  <button className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" onClick={() => setEdit({ id: c.id, name: c.name })} aria-label="Edit"><Pencil className="size-4" /></button>
                  <button className="rounded-lg p-2 text-red-500 hover:bg-red-50" onClick={() => del(c.id, c.name)} aria-label="Delete"><Trash2 className="size-4" /></button>
                </>}
              </li>
            ))}
          </ul>
        )}
      </Card>
      <Sheet open={!!edit} onClose={() => setEdit(null)} title={edit?.id ? "Rename category" : "New category"}
        footer={<Button block size="lg" loading={busy} onClick={save} disabled={!edit?.name.trim()}>Save</Button>}>
        {edit && <Field label="Name" required><Input autoFocus value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} onKeyDown={(e) => e.key === "Enter" && save()} /></Field>}
      </Sheet>
    </div>
  );
}
