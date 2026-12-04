"use client";
/**
 * Dashboard charts (plain SVG/HTML, no chart library).
 * Colour by job: status = good/warning/critical + neutral grey for "out of
 * stock" (always shown with label + count, never colour alone); the two
 * movement series use categorical slots 1/2 (validated: CVD ΔE 26.6).
 * Every chart has a hover tooltip and a table fallback via its legend/labels.
 */
import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { fmtInt } from "@/lib/format";

export const VIZ = {
  series1: "#257de0", // added
  series2: "#f47230", // removed
  good: "#0aac23",
  warning: "#fbb315",
  critical: "#dc3c3d",
  out: "#8a8a8a",
  grid: "#e7e7e7",
  axis: "#c2c2c2",
  ink2: "#666666",
};

export const STATUS_SEGMENTS = [
  { key: "healthy", label: "Healthy", color: VIZ.good, href: "/products?status=in_stock" },
  { key: "low", label: "Low", color: VIZ.warning, href: "/products?status=low_stock" },
  { key: "critical", label: "Critical", color: VIZ.critical, href: "/products?status=critical_stock" },
  { key: "out", label: "Out of stock", color: VIZ.out, href: "/products?status=out_of_stock" },
] as const;

function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [w, setW] = useState(600);
  useEffect(() => {
    if (!ref.current) return;
    const ro = new ResizeObserver(([e]) => setW(Math.max(260, Math.round(e.contentRect.width))));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return { ref, w };
}

function Legend({ items }: { items: { label: string; color: string; value?: string }[] }) {
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-[#666]">
      {items.map((i) => (
        <li key={i.label} className="flex items-center gap-1.5">
          <span className="inline-block size-2.5 rounded-sm" style={{ background: i.color }} />
          {i.label}{i.value !== undefined && <b className="ml-0.5 text-slate-900 tabular-nums">{i.value}</b>}
        </li>
      ))}
    </ul>
  );
}

/** One whole split into status parts (segmented bar). */
export function StatusBar({ counts }: { counts: Record<"healthy" | "low" | "critical" | "out", number> }) {
  const total = STATUS_SEGMENTS.reduce((s, x) => s + counts[x.key], 0);
  const [hover, setHover] = useState<string | null>(null);
  if (!total) return <p className="text-sm text-slate-500">No products yet.</p>;
  return (
    <div>
      <div className="flex h-6 w-full gap-[2px] overflow-hidden rounded" role="img"
        aria-label={STATUS_SEGMENTS.map((s) => `${s.label}: ${counts[s.key]}`).join(", ")}>
        {STATUS_SEGMENTS.filter((s) => counts[s.key] > 0).map((s) => (
          <Link key={s.key} href={s.href} title={`${s.label}: ${counts[s.key]} (${Math.round((counts[s.key] / total) * 100)}%)`}
            onMouseEnter={() => setHover(s.key)} onMouseLeave={() => setHover(null)}
            className="h-full transition-opacity" style={{ width: `${(counts[s.key] / total) * 100}%`, background: s.color, opacity: hover && hover !== s.key ? 0.45 : 1 }} />
        ))}
      </div>
      <ul className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
        {STATUS_SEGMENTS.map((s) => (
          <li key={s.key}>
            <Link href={s.href} className="flex items-center gap-2 rounded-lg px-2 py-1 text-sm hover:bg-slate-50"
              onMouseEnter={() => setHover(s.key)} onMouseLeave={() => setHover(null)}>
              <span className="inline-block size-3 rounded-sm" style={{ background: s.color }} />
              <span className="text-[#666]">{s.label}</span>
              <b className="ml-auto tabular-nums">{fmtInt(counts[s.key])}</b>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

const niceMax = (v: number) => {
  if (v <= 5) return 5;
  const p = 10 ** Math.floor(Math.log10(v));
  const m = v / p;
  return (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * p;
};
const compact = (n: number) => (n >= 10000 ? `${Math.round(n / 1000)}K` : fmtInt(n));

/** Units added vs removed per day — two lines, crosshair tooltip. */
export function MovementChart({ series }: { series: { day: string; added: number; removed: number }[] }) {
  const { ref, w } = useWidth<HTMLDivElement>();
  const [hi, setHi] = useState<number | null>(null);
  const h = 220, padL = 44, padR = 64, padT = 12, padB = 26;
  const max = niceMax(Math.max(1, ...series.map((d) => Math.max(d.added, d.removed))));
  const x = (i: number) => padL + (series.length <= 1 ? 0 : (i / (series.length - 1)) * (w - padL - padR));
  const y = (v: number) => padT + (1 - v / max) * (h - padT - padB);
  const path = (k: "added" | "removed") => series.map((d, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(d[k]).toFixed(1)}`).join("");
  const ticks = [0, max / 2, max];
  const labelEvery = Math.ceil(series.length / Math.max(2, Math.floor((w - padL - padR) / 70)));
  const fmtDay = (s: string) => new Date(s + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
  const last = series.length - 1;
  const endA = series[last]?.added ?? 0, endR = series[last]?.removed ?? 0;
  const tooClose = Math.abs(y(endA) - y(endR)) < 14;

  function onMove(e: React.PointerEvent<SVGSVGElement>) {
    const r = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * w;
    const i = Math.round(((px - padL) / (w - padL - padR)) * (series.length - 1));
    setHi(Math.max(0, Math.min(series.length - 1, i)));
  }

  return (
    <div ref={ref} className="relative">
      <div className="mb-2"><Legend items={[{ label: "Units added", color: VIZ.series1 }, { label: "Units removed", color: VIZ.series2 }]} /></div>
      <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} className="block touch-none select-none" onPointerMove={onMove} onPointerLeave={() => setHi(null)}
        role="img" aria-label="Units added and removed per day">
        {ticks.map((t) => (
          <g key={t}>
            <line x1={padL} x2={w - padR} y1={y(t)} y2={y(t)} stroke={t === 0 ? VIZ.axis : VIZ.grid} strokeWidth={1} />
            <text x={padL - 8} y={y(t) + 4} textAnchor="end" fontSize={11} fill={VIZ.ink2} className="tabular-nums">{compact(t)}</text>
          </g>
        ))}
        {series.map((d, i) => ((i % labelEvery === 0 && (i === last || last - i >= labelEvery * 0.75)) || i === last) && (
          <text key={d.day} x={x(i)} y={h - 6} textAnchor={i === 0 ? "start" : i === last ? "end" : "middle"} fontSize={11} fill={VIZ.ink2}>{fmtDay(d.day)}</text>
        ))}
        <path d={`${path("added")}L${x(last)},${y(0)}L${x(0)},${y(0)}Z`} fill={VIZ.series1} opacity={0.08} />
        <path d={path("added")} fill="none" stroke={VIZ.series1} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
        <path d={path("removed")} fill="none" stroke={VIZ.series2} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
        {series.length > 0 && <>
          <circle cx={x(last)} cy={y(endA)} r={4} fill={VIZ.series1} stroke="#fff" strokeWidth={2} />
          <circle cx={x(last)} cy={y(endR)} r={4} fill={VIZ.series2} stroke="#fff" strokeWidth={2} />
          <text x={x(last) + 8} y={y(endA) + (tooClose && endA >= endR ? -4 : 4)} fontSize={11} fill="#191919" className="tabular-nums">+{fmtInt(endA)}</text>
          <text x={x(last) + 8} y={y(endR) + (tooClose && endA >= endR ? 12 : 4)} fontSize={11} fill="#191919" className="tabular-nums">−{fmtInt(endR)}</text>
        </>}
        {hi !== null && series[hi] && <>
          <line x1={x(hi)} x2={x(hi)} y1={padT} y2={h - padB} stroke={VIZ.axis} strokeWidth={1} />
          <circle cx={x(hi)} cy={y(series[hi].added)} r={4} fill={VIZ.series1} stroke="#fff" strokeWidth={2} />
          <circle cx={x(hi)} cy={y(series[hi].removed)} r={4} fill={VIZ.series2} stroke="#fff" strokeWidth={2} />
        </>}
      </svg>
      {hi !== null && series[hi] && (
        <div className="pointer-events-none absolute top-8 z-10 rounded-lg border border-black/10 bg-white px-3 py-2 text-xs shadow-lg"
          style={{ left: Math.min(Math.max(0, x(hi) + 12), w - 150) }}>
          <div className="font-semibold">{fmtDay(series[hi].day)}</div>
          <div className="flex items-center gap-1.5"><span className="inline-block size-2 rounded-full" style={{ background: VIZ.series1 }} />Added <b className="ml-auto pl-3 tabular-nums">{fmtInt(series[hi].added)}</b></div>
          <div className="flex items-center gap-1.5"><span className="inline-block size-2 rounded-full" style={{ background: VIZ.series2 }} />Removed <b className="ml-auto pl-3 tabular-nums">{fmtInt(series[hi].removed)}</b></div>
        </div>
      )}
    </div>
  );
}

/** Horizontal bars, one series (title names it, so no legend). */
export function TopBars({ rows }: { rows: { id: string; name: string; value: number; unit?: string }[] }) {
  const max = Math.max(1, ...rows.map((r) => r.value));
  if (!rows.length) return <p className="text-sm text-slate-500">No removals in this period.</p>;
  return (
    <ul className="space-y-2.5">
      {rows.map((r) => (
        <li key={r.id} title={`${r.name}: ${fmtInt(r.value)} ${r.unit ?? ""} removed`}>
          <Link href={`/products/${r.id}`} className="group block">
            <div className="mb-1 truncate text-sm text-slate-700 group-hover:text-slate-900" dir="auto">{r.name}</div>
            <div className="flex items-center gap-2">
              <div className="h-3 rounded-r" style={{ width: `${Math.max(2, (r.value / max) * 85)}%`, background: VIZ.series1 }} />
              <span className="text-xs font-semibold tabular-nums text-slate-900">{fmtInt(r.value)}</span>
            </div>
          </Link>
        </li>
      ))}
    </ul>
  );
}

/** Products per category, stacked by status. */
export function CategoryStatusBars({ rows }: { rows: { category: string; healthy: number; low: number; critical: number; out: number }[] }) {
  const max = Math.max(1, ...rows.map((r) => r.healthy + r.low + r.critical + r.out));
  const [tip, setTip] = useState<string | null>(null);
  const totals = useMemo(() => STATUS_SEGMENTS.map((s) => ({ label: s.label, color: s.color })), []);
  if (!rows.length) return <p className="text-sm text-slate-500">No products.</p>;
  return (
    <div>
      <div className="mb-3"><Legend items={totals} /></div>
      <ul className="space-y-2.5">
        {rows.map((r) => {
          const total = r.healthy + r.low + r.critical + r.out;
          return (
            <li key={r.category}>
              <div className="mb-1 flex text-sm text-slate-700"><span className="truncate" dir="auto">{r.category}</span></div>
              <div className="flex items-center gap-2">
                <div className="flex h-3 gap-[2px]" style={{ width: `${(total / max) * 85}%` }}>
                  {STATUS_SEGMENTS.map((s) => r[s.key] > 0 && (
                    <div key={s.key} className="h-full first:rounded-l-[1px] last:rounded-r" style={{ flexGrow: r[s.key], background: s.color }}
                      onMouseEnter={() => setTip(`${r.category} · ${s.label}: ${r[s.key]}`)} onMouseLeave={() => setTip(null)} title={`${s.label}: ${r[s.key]}`} />
                  ))}
                </div>
                <span className="text-xs font-semibold tabular-nums">{fmtInt(total)}</span>
              </div>
            </li>
          );
        })}
      </ul>
      <p className="mt-2 h-4 text-xs text-[#666]">{tip ?? ""}</p>
    </div>
  );
}
