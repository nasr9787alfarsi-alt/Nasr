"use client";
import clsx from "clsx";
import Link from "next/link";
import { forwardRef, useEffect, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes, type TextareaHTMLAttributes } from "react";
import { Loader2, X } from "lucide-react";
import type { StockStatus } from "@/lib/types";
import { STATUS_LABEL } from "@/lib/format";

type Variant = "primary" | "secondary" | "danger" | "success" | "ghost" | "warning";
const variants: Record<Variant, string> = {
  primary: "bg-brand-600 text-white hover:bg-brand-700 active:bg-brand-700 disabled:bg-brand-600/50",
  secondary: "bg-white text-slate-800 border border-slate-300 hover:bg-slate-50 active:bg-slate-100 disabled:text-slate-400",
  danger: "bg-red-600 text-white hover:bg-red-700 active:bg-red-800 disabled:bg-red-600/50",
  success: "bg-emerald-600 text-white hover:bg-emerald-700 active:bg-emerald-800 disabled:bg-emerald-600/50",
  warning: "bg-amber-500 text-white hover:bg-amber-600 disabled:bg-amber-500/50",
  ghost: "text-slate-700 hover:bg-slate-100 active:bg-slate-200",
};
const sizes = { sm: "h-9 px-3 text-sm", md: "h-11 px-4 text-sm", lg: "h-14 px-5 text-base", xl: "h-16 px-6 text-lg" };

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant; size?: keyof typeof sizes; loading?: boolean; icon?: ReactNode; block?: boolean;
}
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = "primary", size = "md", loading, icon, block, className, children, disabled, type = "button", ...rest }, ref) {
  return (
    <button ref={ref} type={type} disabled={disabled || loading}
      className={clsx("inline-flex select-none items-center justify-center gap-2 rounded-xl font-semibold transition disabled:cursor-not-allowed",
        variants[variant], sizes[size], block && "w-full", className)} {...rest}>
      {loading ? <Loader2 className="size-5 animate-spin" /> : icon}
      {children}
    </button>
  );
});

export function LinkButton({ href, variant = "secondary", size = "md", icon, children, className, block }: {
  href: string; variant?: Variant; size?: keyof typeof sizes; icon?: ReactNode; children: ReactNode; className?: string; block?: boolean;
}) {
  return (
    <Link href={href} className={clsx("inline-flex select-none items-center justify-center gap-2 rounded-xl font-semibold transition",
      variants[variant], sizes[size], block && "w-full", className)}>
      {icon}{children}
    </Link>
  );
}

export function Card({ className, children, title, actions, padded = true }: { className?: string; children: ReactNode; title?: ReactNode; actions?: ReactNode; padded?: boolean }) {
  return (
    <section className={clsx("rounded-2xl border border-slate-200 bg-white shadow-sm", className)}>
      {(title || actions) && (
        <header className="flex items-center justify-between gap-3 border-b border-slate-100 px-4 py-3">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">{title}</h2>
          <div className="flex items-center gap-2">{actions}</div>
        </header>
      )}
      <div className={clsx(padded && "p-4")}>{children}</div>
    </section>
  );
}

export function Field({ label, hint, error, children, required, className }: { label: string; hint?: ReactNode; error?: string | null; children: ReactNode; required?: boolean; className?: string }) {
  return (
    <label className={clsx("block", className)}>
      <span className="mb-1 block text-sm font-medium text-slate-700">{label}{required && <span className="text-red-600"> *</span>}</span>
      {children}
      {error ? <span className="mt-1 block text-xs text-red-600">{error}</span> : hint ? <span className="mt-1 block text-xs text-slate-500">{hint}</span> : null}
    </label>
  );
}

const inputCls = "w-full rounded-xl border border-slate-300 bg-white px-3 h-11 text-slate-900 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20 disabled:bg-slate-100 disabled:text-slate-500";
export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(function Input({ className, ...p }, ref) {
  return <input ref={ref} className={clsx(inputCls, className)} {...p} />;
});
export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(function Select({ className, children, ...p }, ref) {
  return <select ref={ref} className={clsx(inputCls, "pr-8", className)} {...p}>{children}</select>;
});
export const Textarea = forwardRef<HTMLTextAreaElement, TextareaHTMLAttributes<HTMLTextAreaElement>>(function Textarea({ className, ...p }, ref) {
  return <textarea ref={ref} className={clsx(inputCls, "h-auto min-h-20 py-2", className)} {...p} />;
});

const statusCls: Record<StockStatus, string> = {
  in_stock: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  low_stock: "bg-amber-50 text-amber-800 ring-amber-600/30",
  critical_stock: "bg-red-50 text-red-700 ring-red-600/20",
  out_of_stock: "bg-slate-200 text-slate-700 ring-slate-500/30",
};
const dotCls: Record<StockStatus, string> = { in_stock: "bg-emerald-500", low_stock: "bg-amber-500", critical_stock: "bg-red-500", out_of_stock: "bg-slate-500" };
export function StatusBadge({ status, className }: { status: StockStatus; className?: string }) {
  return (
    <span className={clsx("inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset", statusCls[status], className)}>
      <span className={clsx("size-2 rounded-full", dotCls[status])} />{STATUS_LABEL[status]}
    </span>
  );
}

export function Badge({ children, color = "slate", className }: { children: ReactNode; color?: "slate" | "blue" | "green" | "red" | "amber" | "violet"; className?: string }) {
  const c = {
    slate: "bg-slate-100 text-slate-700", blue: "bg-blue-50 text-blue-700", green: "bg-emerald-50 text-emerald-700",
    red: "bg-red-50 text-red-700", amber: "bg-amber-50 text-amber-800", violet: "bg-violet-50 text-violet-700",
  }[color];
  return <span className={clsx("inline-flex items-center rounded-md px-2 py-0.5 text-xs font-semibold", c, className)}>{children}</span>;
}

export function Spinner({ className }: { className?: string }) {
  return <Loader2 className={clsx("size-6 animate-spin text-slate-400", className)} />;
}

export function PageLoader() {
  return <div className="flex min-h-[40vh] items-center justify-center"><Spinner className="size-8" /></div>;
}

export function EmptyState({ icon, title, text, action }: { icon?: ReactNode; title: string; text?: ReactNode; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 px-6 py-12 text-center">
      {icon && <div className="mb-1 text-slate-300">{icon}</div>}
      <p className="font-semibold text-slate-700">{title}</p>
      {text && <p className="max-w-sm text-sm text-slate-500">{text}</p>}
      {action && <div className="mt-3">{action}</div>}
    </div>
  );
}

export function ErrorBox({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  if (!error) return null;
  const msg = (error as { message?: string }).message ?? String(error);
  return (
    <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">
      {msg}
      {onRetry && <button className="ml-2 font-semibold underline" onClick={onRetry}>Retry</button>}
    </div>
  );
}

export function PageHeader({ title, subtitle, actions, back }: { title: ReactNode; subtitle?: ReactNode; actions?: ReactNode; back?: ReactNode }) {
  return (
    <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
      <div className="min-w-0">
        {back}
        <h1 className="truncate text-2xl font-bold tracking-tight text-slate-900">{title}</h1>
        {subtitle && <p className="mt-0.5 text-sm text-slate-500">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}

/** Bottom sheet on mobile, centred dialog on desktop. */
export function Sheet({ open, onClose, title, children, footer, wide }: { open: boolean; onClose: () => void; title: ReactNode; children: ReactNode; footer?: ReactNode; wide?: boolean }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center md:items-center" role="dialog" aria-modal="true">
      <div className="absolute inset-0 bg-slate-900/50" onClick={onClose} />
      <div className={clsx("relative flex max-h-[92dvh] w-full flex-col rounded-t-3xl bg-white shadow-xl md:rounded-2xl", wide ? "md:max-w-2xl" : "md:max-w-md")}>
        <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
          <h3 className="text-lg font-bold">{title}</h3>
          <button onClick={onClose} className="-mr-2 rounded-full p-2 text-slate-500 hover:bg-slate-100" aria-label="Close"><X className="size-5" /></button>
        </div>
        <div className="flex-1 overflow-y-auto px-5 py-4">{children}</div>
        {footer && <div className="safe-bottom border-t border-slate-100 px-5 py-4">{footer}</div>}
      </div>
    </div>
  );
}

export function Stat({ label, value, tone = "slate", icon, href }: { label: string; value: ReactNode; tone?: "slate" | "amber" | "red" | "blue" | "green"; icon?: ReactNode; href?: string }) {
  const toneCls = { slate: "text-slate-900", amber: "text-amber-600", red: "text-red-600", blue: "text-brand-600", green: "text-emerald-600" }[tone];
  const inner = (
    <div className="flex h-full flex-col justify-between rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-slate-300">
      <div className="flex items-center justify-between text-sm font-medium text-slate-500">{label}{icon}</div>
      <div className={clsx("mt-2 text-3xl font-bold tabular", toneCls)}>{value}</div>
    </div>
  );
  return href ? <Link href={href} className="block">{inner}</Link> : inner;
}

/** Big +/- quantity stepper for gloves-on usage. */
export function QtyStepper({ value, onChange, min = 1, max = 1_000_000 }: { value: number; onChange: (v: number) => void; min?: number; max?: number }) {
  const set = (v: number) => onChange(Math.max(min, Math.min(max, Number.isFinite(v) ? Math.trunc(v) : min)));
  return (
    <div className="flex items-stretch gap-2">
      <button type="button" onClick={() => set(value - 1)} disabled={value <= min}
        className="flex h-16 w-16 items-center justify-center rounded-2xl border border-slate-300 bg-white text-3xl font-bold active:bg-slate-100 disabled:opacity-40" aria-label="Decrease">−</button>
      <input inputMode="numeric" pattern="[0-9]*" value={Number.isFinite(value) ? value : ""} aria-label="Quantity"
        onChange={(e) => set(parseInt(e.target.value.replace(/\D/g, "") || "0", 10))}
        onFocus={(e) => e.currentTarget.select()}
        className="h-16 min-w-0 flex-1 rounded-2xl border border-slate-300 text-center text-3xl font-bold tabular focus:border-brand-500 focus:outline-none" />
      <button type="button" onClick={() => set(value + 1)} disabled={value >= max}
        className="flex h-16 w-16 items-center justify-center rounded-2xl border border-slate-300 bg-white text-3xl font-bold active:bg-slate-100 disabled:opacity-40" aria-label="Increase">+</button>
    </div>
  );
}
