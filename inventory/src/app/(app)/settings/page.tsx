"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { toast } from "sonner";
import { ChevronRight, Download, RefreshCw } from "lucide-react";
import { Button, Card, Field, Input, PageHeader, Select } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { errorMessage } from "@/lib/errors";
import { refreshCatalog } from "@/lib/queries";
import { getEnginePreference, setEnginePreference, type EnginePreference } from "@/lib/barcode";
import type { Settings } from "@/lib/types";

export default function SettingsPage() {
  const { profile, settings, can, refresh } = useAuth();
  const [s, setS] = useState<Settings | null>(settings);
  const [name, setName] = useState(profile?.name ?? "");
  const [pw, setPw] = useState("");
  const [engine, setEngine] = useState<EnginePreference>("auto");
  const [busy, setBusy] = useState<string | null>(null);
  useEffect(() => setS(settings), [settings]);
  useEffect(() => setEngine(getEnginePreference()), []);

  async function saveSettings() {
    if (!s) return;
    setBusy("settings");
    const { error } = await getSupabase().from("settings").update({
      company_name: s.company_name, currency: s.currency.toUpperCase(), allow_negative_stock: s.allow_negative_stock,
      employees_can_create_products: s.employees_can_create_products,
      expiry_warning_days: s.expiry_warning_days ?? 30, backup_retention_days: s.backup_retention_days ?? 30,
    }).eq("id", 1);
    setBusy(null);
    if (error) return toast.error(errorMessage(error));
    toast.success("Settings saved"); refresh();
  }
  async function saveName() {
    setBusy("name");
    const { error } = await getSupabase().from("profiles").update({ name: name.trim() }).eq("id", profile!.id);
    setBusy(null);
    if (error) return toast.error(errorMessage(error));
    toast.success("Name updated"); refresh();
  }
  async function savePw() {
    if (pw.length < 8) return toast.error("At least 8 characters");
    setBusy("pw");
    const { error } = await getSupabase().auth.updateUser({ password: pw });
    setBusy(null);
    if (error) return toast.error(errorMessage(error));
    setPw(""); toast.success("Password changed");
  }

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <PageHeader title="Settings" />

      {can("admin") && s && (
        <Card title="Company (admin)">
          <div className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Company / warehouse name"><Input value={s.company_name} onChange={(e) => setS({ ...s, company_name: e.target.value })} /></Field>
              <Field label="Currency (ISO code)" hint="e.g. USD, OMR, SAR, AED, EUR"><Input value={s.currency} maxLength={3} onChange={(e) => setS({ ...s, currency: e.target.value.toUpperCase() })} /></Field>
            </div>
            <label className="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
              <input type="checkbox" className="mt-1" checked={s.allow_negative_stock} onChange={(e) => setS({ ...s, allow_negative_stock: e.target.checked })} />
              <span><b className="text-sm">Allow negative stock</b><span className="block text-xs text-slate-500">Off (recommended): removing more than is in stock is refused. Turn on only if you deliberately record removals before receiving.</span></span>
            </label>
            <label className="flex items-start gap-3 rounded-xl border border-slate-200 p-3">
              <input type="checkbox" className="mt-1" checked={s.employees_can_create_products} onChange={(e) => setS({ ...s, employees_can_create_products: e.target.checked })} />
              <span><b className="text-sm">Employees can create products</b><span className="block text-xs text-slate-500">Lets employees create a product when they scan an unknown barcode.</span></span>
            </label>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Expiry warning (days)" hint="Products expiring within this many days are flagged and notified.">
                <Input type="number" min={0} max={3650} value={s.expiry_warning_days ?? 30} onChange={(e) => setS({ ...s, expiry_warning_days: Number(e.target.value) })} />
              </Field>
              <Field label="Keep backups for (days)" hint="Older nightly backups are deleted automatically (the newest 3 are always kept).">
                <Input type="number" min={1} max={3650} value={s.backup_retention_days ?? 30} onChange={(e) => setS({ ...s, backup_retention_days: Number(e.target.value) })} />
              </Field>
            </div>
            <Button loading={busy === "settings"} onClick={saveSettings}>Save company settings</Button>
          </div>
        </Card>
      )}

      <Card title="Master data" padded={false}>
        <ul className="divide-y divide-slate-100">
          {[["/categories", "Categories"], ["/suppliers", "Suppliers"], ["/locations", "Locations"],
            ...(can("admin") ? [["/permissions", "Roles & permissions"], ["/excel", "Excel sync"], ["/backups", "Backups"]] : [])].map(([href, label]) => (
            <li key={href}><Link href={href} className="flex items-center justify-between px-4 py-3 font-medium hover:bg-slate-50">{label}<ChevronRight className="size-4 text-slate-400" /></Link></li>
          ))}
        </ul>
      </Card>

      <Card title="Scanner (this device)">
        <div className="space-y-3">
          <Field label="Decoder" hint="Auto uses the phone's built-in detector when available (Android Chrome), otherwise ZXing WebAssembly (iPhone).">
            <Select value={engine} onChange={(e) => { const v = e.target.value as EnginePreference; setEngine(v); setEnginePreference(v); toast.success("Saved for this device"); }}>
              <option value="auto">Auto (recommended)</option><option value="native">Native BarcodeDetector</option><option value="zxing">ZXing WebAssembly</option>
            </Select>
          </Field>
          <Button variant="secondary" icon={<RefreshCw className="size-4" />} loading={busy === "cat"}
            onClick={async () => { setBusy("cat"); try { const n = await refreshCatalog(); toast.success(`${n} products cached for offline lookups`); } catch (e) { toast.error(errorMessage(e)); } setBusy(null); }}>
            Refresh offline product cache
          </Button>
        </div>
      </Card>

      <Card title="My account">
        <div className="space-y-4">
          <div className="text-sm text-slate-500">{profile?.email} · <span className="capitalize">{profile?.role}</span></div>
          <div className="flex gap-2"><Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Your name" /><Button loading={busy === "name"} onClick={saveName}>Save</Button></div>
          <div className="flex gap-2"><Input type="password" value={pw} onChange={(e) => setPw(e.target.value)} placeholder="New password" autoComplete="new-password" /><Button variant="secondary" loading={busy === "pw"} onClick={savePw}>Change</Button></div>
        </div>
      </Card>

      <Card title="Install on your phone">
        <div className="flex gap-3 text-sm text-slate-600">
          <Download className="size-5 shrink-0 text-brand-600" />
          <div><b>iPhone (Safari):</b> Share → “Add to Home Screen”. <b>Android (Chrome):</b> menu ⋮ → “Install app”. It then opens full-screen like a native app.</div>
        </div>
      </Card>
    </div>
  );
}
