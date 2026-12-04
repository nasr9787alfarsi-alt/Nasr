"use client";
/** CSV / Excel / PDF(print) export helpers. */
import { fmtDateTime } from "./format";
export interface ExportColumn<T> { header: string; value: (row: T) => string | number | boolean | null | undefined; width?: number }

function download(blob: Blob, fileName: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = fileName;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}

const stamp = () => new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-");

export function exportCsv<T>(name: string, columns: ExportColumn<T>[], rows: T[]) {
  const esc = (v: unknown) => {
    if (v === null || v === undefined) return "";
    let s = String(v);
    // Neutralise spreadsheet formula injection.
    if (/^[=+\-@\t\r]/.test(s) && !/^-?\d+(\.\d+)?$/.test(s)) s = "'" + s;
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const lines = [columns.map((c) => esc(c.header)).join(","), ...rows.map((r) => columns.map((c) => esc(c.value(r))).join(","))];
  // BOM so Excel opens UTF-8 (Arabic names) correctly.
  download(new Blob(["﻿" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" }), `${name}-${stamp()}.csv`);
}

export async function exportXlsx<T>(name: string, columns: ExportColumn<T>[], rows: T[]) {
  const { default: writeXlsxFile } = await import("write-excel-file/browser");
  const header = columns.map((c) => ({ value: c.header, fontWeight: "bold" as const }));
  const data = rows.map((r) => columns.map((c) => {
    const v = c.value(r);
    if (v === null || v === undefined || v === "") return null;
    if (typeof v === "number") return { value: v, type: Number };
    if (typeof v === "boolean") return { value: v, type: Boolean };
    return { value: String(v), type: String };
  }));
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  await writeXlsxFile([header, ...data] as any, { columns: columns.map((c) => ({ width: c.width ?? 18 })) }).toFile(`${name}-${stamp()}.xlsx`);
}

const html = (s: unknown) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);

/** Opens a print-ready report; the browser's "Save as PDF" creates the PDF (Arabic-safe). */
export function printReport<T>(title: string, columns: ExportColumn<T>[], rows: T[], subtitle = "", summary: [string, string][] = []) {
  const w = window.open("", "_blank");
  if (!w) { alert("Allow pop-ups to print / save as PDF."); return; }
  w.document.write(`<!doctype html><html><head><meta charset="utf-8"><title>${html(title)}</title>
<style>
  body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Arabic",Arial,sans-serif;color:#0f172a;margin:24px;font-size:12px}
  h1{font-size:20px;margin:0} .sub{color:#64748b;margin:4px 0 16px}
  .sum{display:flex;gap:24px;margin:0 0 16px} .sum div{border:1px solid #e2e8f0;border-radius:8px;padding:8px 12px} .sum b{display:block;font-size:16px}
  table{width:100%;border-collapse:collapse} th,td{border-bottom:1px solid #e2e8f0;padding:6px 8px;text-align:left;vertical-align:top}
  th{background:#f1f5f9;font-size:11px;text-transform:uppercase;letter-spacing:.03em} tr{page-break-inside:avoid}
  @page{margin:14mm}
</style></head><body>
<h1>${html(title)}</h1><div class="sub">${html(subtitle)} · Generated ${html(fmtDateTime(new Date().toISOString()))} (Oman time)</div>
${summary.length ? `<div class="sum">${summary.map(([k, v]) => `<div>${html(k)}<b>${html(v)}</b></div>`).join("")}</div>` : ""}
<table><thead><tr>${columns.map((c) => `<th>${html(c.header)}</th>`).join("")}</tr></thead>
<tbody>${rows.map((r) => `<tr>${columns.map((c) => `<td dir="auto">${html(c.value(r))}</td>`).join("")}</tr>`).join("")}</tbody></table>
<script>window.onload=()=>setTimeout(()=>window.print(),200)</script></body></html>`);
  w.document.close();
}
