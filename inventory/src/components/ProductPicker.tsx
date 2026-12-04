"use client";
import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { searchProducts } from "@/lib/queries";
import type { Product } from "@/lib/types";
import { Input, StatusBadge } from "./ui";

export function ProductPicker({ onPick, placeholder = "Search product to add…", exclude = [] }: { onPick: (p: Product) => void; placeholder?: string; exclude?: string[] }) {
  const [q, setQ] = useState("");
  const [rows, setRows] = useState<Product[]>([]);
  const [open, setOpen] = useState(false);
  useEffect(() => {
    if (!q.trim()) { setRows([]); return; }
    const t = setTimeout(() => searchProducts({ q, limit: 12 }).then(setRows).catch(() => setRows([])), 200);
    return () => clearTimeout(t);
  }, [q]);
  return (
    <div className="relative">
      <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-400" />
      <Input value={q} onChange={(e) => { setQ(e.target.value); setOpen(true); }} onFocus={() => setOpen(true)} placeholder={placeholder} className="pl-9" />
      {open && rows.length > 0 && (
        <ul className="absolute z-20 mt-1 max-h-72 w-full overflow-y-auto rounded-xl border border-slate-200 bg-white shadow-lg">
          {rows.filter((r) => !exclude.includes(r.id)).map((p) => (
            <li key={p.id}>
              <button type="button" className="flex w-full items-center gap-3 px-3 py-2 text-left hover:bg-slate-50"
                onClick={() => { onPick(p); setQ(""); setRows([]); setOpen(false); }}>
                <div className="min-w-0 flex-1">
                  <div className="truncate text-sm font-semibold" dir="auto">{p.name}</div>
                  <div className="font-mono text-xs text-slate-500">{p.sku ?? ""} {p.barcode ?? ""}</div>
                </div>
                <span className="text-sm font-bold tabular">{p.current_stock}</span>
                <StatusBadge status={p.status} />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
