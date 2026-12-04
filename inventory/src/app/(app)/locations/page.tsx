"use client";
import { useMemo, useState } from "react";
import Link from "next/link";
import { useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { ChevronRight, MapPin, Pencil, Plus, Trash2, Wand2 } from "lucide-react";
import { Button, Card, EmptyState, Field, Input, PageHeader, PageLoader, Select, Sheet } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { useLocations } from "@/lib/queries";
import type { LocationKind, LocationRow } from "@/lib/types";

const KINDS: LocationKind[] = ["warehouse", "zone", "rack", "shelf", "bin"];
const childKind = (k?: LocationKind): LocationKind => (k === "warehouse" ? "rack" : k === "zone" ? "rack" : k === "rack" ? "shelf" : k === "shelf" ? "bin" : "warehouse");

export default function LocationsPage() {
  const { can, allowed } = useAuth();
  const qc = useQueryClient();
  const { data = [], isLoading } = useLocations();
  const [edit, setEdit] = useState<{ id?: string; parent_id: string | null; name: string; kind: LocationKind } | null>(null);
  const [wizard, setWizard] = useState(false);
  const [busy, setBusy] = useState(false);

  const children = useMemo(() => {
    const m = new Map<string | null, LocationRow[]>();
    data.forEach((l) => m.set(l.parent_id, [...(m.get(l.parent_id) ?? []), l]));
    m.forEach((list) => list.sort((a, b) => a.sort_order - b.sort_order || a.name.localeCompare(b.name, undefined, { numeric: true })));
    return m;
  }, [data]);

  const refresh = () => { qc.invalidateQueries({ queryKey: ["locations"] }); qc.invalidateQueries({ queryKey: ["products"] }); };

  async function save() {
    if (!edit || !edit.name.trim()) return;
    setBusy(true);
    const sb = getSupabase();
    const payload = { name: edit.name.trim(), kind: edit.kind, parent_id: edit.parent_id };
    const { error } = edit.id ? await sb.from("locations").update(payload).eq("id", edit.id) : await sb.from("locations").insert(payload);
    setBusy(false);
    if (error) return toast.error(errorMessage(error));
    toast.success("Saved"); setEdit(null); refresh();
  }
  async function del(l: LocationRow) {
    if (!confirm(`Delete "${l.path}"? Only empty locations without sub-locations or stock can be deleted.`)) return;
    const { error } = await getSupabase().from("locations").delete().eq("id", l.id);
    if (error) return toast.error(/foreign key|violates/i.test(error.message) ? "This location still has sub-locations or stock." : errorMessage(error));
    toast.success("Deleted"); refresh();
  }

  const render = (parent: string | null, depth: number): React.ReactNode =>
    (children.get(parent) ?? []).map((l) => (
      <div key={l.id}>
        <div className="group flex items-center gap-2 border-b border-slate-100 py-2.5 pr-2" style={{ paddingLeft: 12 + depth * 22 }}>
          {depth > 0 && <ChevronRight className="size-4 text-slate-300" />}
          <MapPin className={`size-4 ${l.kind === "warehouse" ? "text-brand-600" : "text-slate-400"}`} />
          <Link href={`/products?location=${l.id}`} className="font-medium hover:text-brand-700">{l.name}</Link>
          <span className={`rounded px-1.5 text-[11px] font-semibold uppercase ${depth === 0 ? "bg-brand-100 text-brand-700" : "bg-slate-100 text-slate-500"}`}>{depth === 0 ? "store" : l.kind}</span>
          <div className="flex-1" />
          {allowed("locations.manage") && (
            <div className="flex gap-1">
              <button className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" title="Add inside" onClick={() => setEdit({ parent_id: l.id, name: "", kind: childKind(l.kind) })}><Plus className="size-4" /></button>
              <button className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" title="Edit" onClick={() => setEdit({ id: l.id, parent_id: l.parent_id, name: l.name, kind: l.kind })}><Pencil className="size-4" /></button>
              {can("admin") && <button className="rounded-lg p-2 text-red-500 hover:bg-red-50" title="Delete" onClick={() => del(l)}><Trash2 className="size-4" /></button>}
            </div>
          )}
        </div>
        {render(l.id, depth + 1)}
      </div>
    ));

  return (
    <div>
      <PageHeader title="Locations" subtitle="Store → Rack → Shelf. Each top-level location is a STORE: stock is counted per store, and technicians can only change stock in the stores assigned to them (Users page)."
        actions={allowed("locations.manage") && <>
          <Button variant="secondary" icon={<Wand2 className="size-4" />} onClick={() => setWizard(true)}>Quick setup</Button>
          <Button icon={<Plus className="size-4" />} onClick={() => setEdit({ parent_id: null, name: "", kind: "warehouse" })}>Add store</Button>
        </>} />
      <Card padded={false}>
        {isLoading ? <PageLoader /> : data.length === 0 ? (
          <EmptyState icon={<MapPin className="size-12" />} title="No locations yet"
            text="Create your warehouse layout. Quick setup builds racks and shelves in one step."
            action={allowed("locations.manage") && <Button icon={<Wand2 className="size-4" />} onClick={() => setWizard(true)}>Quick setup</Button>} />
        ) : <div>{render(null, 0)}</div>}
      </Card>

      <Sheet open={!!edit} onClose={() => setEdit(null)} title={edit?.id ? "Edit location" : "New location"}
        footer={<Button block size="lg" loading={busy} onClick={save} disabled={!edit?.name.trim()}>Save</Button>}>
        {edit && (
          <div className="space-y-4">
            <Field label="Name" required><Input autoFocus value={edit.name} onChange={(e) => setEdit({ ...edit, name: e.target.value })} placeholder="e.g. Rack A or Shelf 03" /></Field>
            <Field label="Type">
              <Select value={edit.kind} onChange={(e) => setEdit({ ...edit, kind: e.target.value as LocationKind })}>
                {KINDS.map((k) => <option key={k} value={k}>{k}</option>)}
              </Select>
            </Field>
            <Field label="Inside">
              <Select value={edit.parent_id ?? ""} onChange={(e) => setEdit({ ...edit, parent_id: e.target.value || null })}>
                <option value="">— Top level —</option>
                {data.filter((l) => l.id !== edit.id).map((l) => <option key={l.id} value={l.id}>{l.path}</option>)}
              </Select>
            </Field>
          </div>
        )}
      </Sheet>

      <QuickSetup open={wizard} onClose={() => setWizard(false)} onDone={refresh} existing={data} />
    </div>
  );
}

function QuickSetup({ open, onClose, onDone, existing }: { open: boolean; onClose: () => void; onDone: () => void; existing: LocationRow[] }) {
  const [warehouse, setWarehouse] = useState("Main Warehouse");
  const [racks, setRacks] = useState("A-D");
  const [shelves, setShelves] = useState(5);
  const [busy, setBusy] = useState(false);

  const rackNames = useMemo(() => {
    const m = racks.trim().toUpperCase().match(/^([A-Z])\s*-\s*([A-Z])$/);
    if (m) { const out = []; for (let c = m[1].charCodeAt(0); c <= m[2].charCodeAt(0); c++) out.push(String.fromCharCode(c)); return out; }
    const n = racks.trim().match(/^(\d+)\s*-\s*(\d+)$/);
    if (n) { const out = []; for (let i = +n[1]; i <= +n[2] && out.length < 100; i++) out.push(String(i).padStart(2, "0")); return out; }
    return racks.split(",").map((s) => s.trim()).filter(Boolean);
  }, [racks]);

  async function run() {
    setBusy(true);
    const sb = getSupabase();
    try {
      const wh = existing.find((l) => l.parent_id === null && l.name.toLowerCase() === warehouse.trim().toLowerCase());
      let whId = wh?.id;
      if (!whId) {
        const { data, error } = await sb.from("locations").insert({ name: warehouse.trim(), kind: "warehouse" }).select("id").single();
        if (error) throw error; whId = data.id;
      }
      for (const [i, r] of rackNames.entries()) {
        const name = `Rack ${r}`;
        let rackId = existing.find((l) => l.parent_id === whId && l.name === name)?.id;
        if (!rackId) {
          const { data, error } = await sb.from("locations").insert({ name, kind: "rack", parent_id: whId, sort_order: i }).select("id").single();
          if (error) throw error; rackId = data.id;
        }
        const shelfRows = Array.from({ length: shelves }, (_, j) => ({ name: `Shelf ${String(j + 1).padStart(2, "0")}`, kind: "shelf", parent_id: rackId, sort_order: j }))
          .filter((s) => !existing.some((l) => l.parent_id === rackId && l.name === s.name));
        if (shelfRows.length) { const { error } = await sb.from("locations").insert(shelfRows); if (error) throw error; }
      }
      toast.success(`Created ${rackNames.length} racks × ${shelves} shelves`);
      onDone(); onClose();
    } catch (e) {
      toast.error(errorMessage(e));
    } finally { setBusy(false); }
  }

  return (
    <Sheet open={open} onClose={onClose} title="Quick setup"
      footer={<Button block size="lg" loading={busy} disabled={!warehouse.trim() || !rackNames.length} onClick={run}>Create {rackNames.length} racks × {shelves} shelves</Button>}>
      <div className="space-y-4">
        <Field label="Store name"><Input value={warehouse} onChange={(e) => setWarehouse(e.target.value)} /></Field>
        <Field label="Racks" hint='Range "A-D", "1-10", or a list "A, B, Cold room"'><Input value={racks} onChange={(e) => setRacks(e.target.value)} /></Field>
        <Field label="Shelves per rack"><Input type="number" min={1} max={50} value={shelves} onChange={(e) => setShelves(Math.max(1, Math.min(50, +e.target.value || 1)))} /></Field>
        <p className="text-sm text-slate-500">Preview: {warehouse} → Rack {rackNames[0] ?? "?"} → Shelf 01 … Shelf {String(shelves).padStart(2, "0")}. Existing locations are kept.</p>
      </div>
    </Sheet>
  );
}
