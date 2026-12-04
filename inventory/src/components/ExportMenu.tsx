"use client";
import { useState } from "react";
import { Download, FileSpreadsheet, FileText, Printer } from "lucide-react";
import { toast } from "sonner";
import { exportCsv, exportXlsx, printReport, type ExportColumn } from "@/lib/export";
import { errorMessage } from "@/lib/errors";
import { Button } from "./ui";

export function ExportMenu<T>({ name, title, columns, load, subtitle, summary }: {
  name: string; title: string; columns: ExportColumn<T>[]; load: () => Promise<T[]>; subtitle?: string; summary?: [string, string][];
}) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const run = async (kind: "csv" | "xlsx" | "pdf") => {
    setBusy(true); setOpen(false);
    try {
      const rows = await load();
      if (kind === "csv") exportCsv(name, columns, rows);
      else if (kind === "xlsx") await exportXlsx(name, columns, rows);
      else printReport(title, columns, rows, subtitle, summary);
    } catch (e) {
      toast.error(errorMessage(e));
    } finally { setBusy(false); }
  };
  return (
    <div className="relative">
      <Button variant="secondary" loading={busy} icon={<Download className="size-4" />} onClick={() => setOpen((o) => !o)}>Export</Button>
      {open && (
        <>
          <div className="fixed inset-0 z-30" onClick={() => setOpen(false)} />
          <div className="absolute right-0 z-40 mt-2 w-48 overflow-hidden rounded-xl border border-slate-200 bg-white shadow-lg">
            <MenuItem icon={<FileText className="size-4" />} label="CSV" onClick={() => run("csv")} />
            <MenuItem icon={<FileSpreadsheet className="size-4" />} label="Excel (.xlsx)" onClick={() => run("xlsx")} />
            <MenuItem icon={<Printer className="size-4" />} label="PDF / Print" onClick={() => run("pdf")} />
          </div>
        </>
      )}
    </div>
  );
}
function MenuItem({ icon, label, onClick }: { icon: React.ReactNode; label: string; onClick: () => void }) {
  return <button onClick={onClick} className="flex w-full items-center gap-2 px-4 py-2.5 text-left text-sm font-medium hover:bg-slate-50">{icon}{label}</button>;
}
