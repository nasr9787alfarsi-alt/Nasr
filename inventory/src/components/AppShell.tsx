"use client";
import clsx from "clsx";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { toast } from "sonner";
import { ArrowLeftRight, BarChart3, Bell, Boxes, Camera, ClipboardCheck, ClipboardList, Cloud, CloudOff, DatabaseBackup, FileSpreadsheet, KeyRound, LayoutDashboard, LogOut, MapPin, Menu, Package, ScanBarcode, ScanLine, Settings, ShieldCheck, Tag, Truck, Users, Zap } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { getSupabase } from "@/lib/supabase/client";
import { useActiveStore } from "@/lib/stores";
import { Store as StoreIcon } from "lucide-react";
import { useAuth } from "@/lib/auth";
import { useNotifications, refreshCatalog, useInvalidateStock } from "@/lib/queries";
import { getFailed, getQueue, onQueueChange, syncQueue } from "@/lib/offline";
import type { Role } from "@/lib/types";
import { Button, PageLoader, Sheet } from "./ui";

interface NavItem { href: string; label: string; icon: ReactNode; min?: Role; perm?: string[] }
const NAV: NavItem[] = [
  { href: "/", label: "Dashboard", icon: <LayoutDashboard className="size-5" /> },
  { href: "/products", label: "Products", icon: <Package className="size-5" /> },
  { href: "/scan", label: "Scan", icon: <ScanBarcode className="size-5" /> },
  { href: "/scan/quick", label: "Quick Scan", icon: <Zap className="size-5" /> },
  { href: "/visual-search", label: "Photo Search", icon: <Camera className="size-5" /> },
  { href: "/movements", label: "Stock Movements", icon: <ArrowLeftRight className="size-5" /> },
  { href: "/locations", label: "Locations", icon: <MapPin className="size-5" /> },
  { href: "/stock-takes", label: "Stock-takes", icon: <ClipboardCheck className="size-5" />, perm: ["stock_count.perform", "stock_count.manage"] },
  { href: "/restock", label: "Restock", icon: <Truck className="size-5" />, perm: ["restock.manage"] },
  { href: "/reports", label: "Reports", icon: <BarChart3 className="size-5" />, perm: ["reports.view"] },
  { href: "/labels", label: "Barcode Labels", icon: <Tag className="size-5" />, min: "manager" },
  { href: "/users", label: "Users", icon: <Users className="size-5" />, min: "manager" },
  { href: "/audit", label: "Audit Log", icon: <ShieldCheck className="size-5" />, perm: ["audit.view"] },
  { href: "/excel", label: "Excel Workbook", icon: <FileSpreadsheet className="size-5" />, perm: ["excel.manage"] },
  { href: "/permissions", label: "Permissions", icon: <KeyRound className="size-5" />, min: "admin" },
  { href: "/backups", label: "Backups", icon: <DatabaseBackup className="size-5" />, perm: ["backups.manage"] },
  { href: "/settings", label: "Settings", icon: <Settings className="size-5" /> },
];

function useOnline() {
  const [online, setOnline] = useState(true);
  useEffect(() => {
    setOnline(navigator.onLine);
    const on = () => setOnline(true), off = () => setOnline(false);
    window.addEventListener("online", on); window.addEventListener("offline", off);
    return () => { window.removeEventListener("online", on); window.removeEventListener("offline", off); };
  }, []);
  return online;
}

function isActive(path: string, href: string) {
  if (href === "/") return path === "/";
  if (href === "/scan") return path === "/scan";
  return path === href || path.startsWith(href + "/");
}

export function AppShell({ children }: { children: ReactNode }) {
  const { loading, session, profile, settings, can, allowed, signOut } = useAuth();
  const excel = useExcelHealth(!!profile?.active && allowed("excel.manage"));
  const path = usePathname();
  const online = useOnline();
  const [moreOpen, setMoreOpen] = useState(false);
  const [queued, setQueued] = useState(0);
  const [failed, setFailed] = useState(0);
  const invalidate = useInvalidateStock();
  const { data: notes } = useNotifications(profile?.active ? profile.id : undefined);
  const unread = notes?.filter((n) => !n.read).length ?? 0;

  // Offline queue bookkeeping + sync when the connection returns.
  useEffect(() => {
    const refresh = async () => { setQueued((await getQueue()).length); setFailed((await getFailed()).length); };
    refresh();
    return onQueueChange(refresh);
  }, []);
  useEffect(() => {
    if (!online || !profile?.active) return;
    syncQueue(profile.id).then(({ synced, failed }) => {
      if (synced) { toast.success(`Synced ${synced} offline action${synced > 1 ? "s" : ""}.`); invalidate(); }
      if (failed) toast.error(`${failed} offline action${failed > 1 ? "s were" : " was"} rejected. See Alerts.`);
    });
    refreshCatalog().catch(() => {});
    const t = setInterval(() => refreshCatalog().catch(() => {}), 10 * 60_000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [online, profile?.id, profile?.active]);

  if (loading) return <PageLoader />;
  if (!session) {
    if (typeof window !== "undefined") window.location.href = "/login";
    return <PageLoader />;
  }
  if (!profile || !profile.active) {
    return (
      <div className="flex min-h-dvh items-center justify-center p-6">
        <div className="max-w-sm rounded-2xl border border-slate-200 bg-white p-6 text-center shadow-sm">
          <ClipboardList className="mx-auto mb-3 size-10 text-slate-400" />
          <h1 className="text-lg font-bold">Waiting for approval</h1>
          <p className="mt-2 text-sm text-slate-600">
            Your account <b>{session.user.email}</b> was created. An admin or manager must activate it before you can use the inventory.
          </p>
          <Button className="mt-5" variant="secondary" block onClick={signOut} icon={<LogOut className="size-4" />}>Sign out</Button>
        </div>
      </div>
    );
  }

  const items = NAV.filter((n) => (!n.min || can(n.min)) && (!n.perm || n.perm.some(allowed)));
  const scanPage = path.startsWith("/scan");

  return (
    <div className="min-h-dvh md:flex">
      {/* Sidebar (desktop) */}
      <aside className="sticky top-0 hidden h-dvh w-64 shrink-0 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="flex items-center gap-2 px-5 py-5">
          <div className="flex size-9 items-center justify-center rounded-xl bg-brand-600 text-white"><Boxes className="size-5" /></div>
          <div className="min-w-0">
            <div className="truncate font-bold leading-tight">{settings?.company_name ?? "Inventory"}</div>
            <div className="text-xs text-slate-500">Inventory system</div>
          </div>
        </div>
        <nav className="flex-1 space-y-0.5 overflow-y-auto px-3">
          {items.map((n) => (
            <Link key={n.href} href={n.href}
              className={clsx("flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium",
                isActive(path, n.href) ? "bg-brand-50 text-brand-700" : "text-slate-600 hover:bg-slate-50 hover:text-slate-900")}>
              {n.icon}{n.label}
            </Link>
          ))}
        </nav>
        <div className="border-t border-slate-200 p-3">
          <div className="px-2 pb-2 text-sm">
            <div className="truncate font-semibold">{profile.name || profile.email}</div>
            <div className="text-xs capitalize text-slate-500">{profile.role}</div>
          </div>
          <Button variant="ghost" size="sm" block className="justify-start" onClick={signOut} icon={<LogOut className="size-4" />}>Sign out</Button>
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        {/* Top bar */}
        <header className="safe-top sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur no-print">
          <div className="flex h-14 min-w-0 items-center gap-2 px-4 sm:gap-3">
            <Link href="/" className="flex min-w-0 shrink items-center gap-2 md:hidden">
              <div className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-brand-600 text-white"><Boxes className="size-4" /></div>
              <span className="min-w-0 truncate font-bold">{settings?.company_name ?? "Inventory"}</span>
            </Link>
            <div className="flex-1" />
            <StorePicker />
            {(queued > 0 || failed > 0) && (
              <Link href="/alerts" className={clsx("rounded-full px-2.5 py-1 text-xs font-semibold", failed ? "bg-red-100 text-red-700" : "bg-amber-100 text-amber-800")}>
                {queued > 0 && `${queued} pending sync`}{queued > 0 && failed > 0 && " · "}{failed > 0 && `${failed} rejected`}
              </Link>
            )}
            {excel && (
              <Link href="/excel" title={excel.title} className={clsx("flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold", excel.cls)}>
                <FileSpreadsheet className="size-4" /><span className="hidden sm:inline">{excel.label}</span>
              </Link>
            )}
            <span className={clsx("flex items-center gap-1 text-xs font-semibold", online ? "text-emerald-600" : "text-red-600")} title={online ? "Online" : "Offline"}>
              {online ? <Cloud className="size-4" /> : <CloudOff className="size-4" />}
              <span className="hidden sm:inline">{online ? "Online" : "Offline"}</span>
            </span>
            <Link href="/alerts" className="relative rounded-full p-2 text-slate-600 hover:bg-slate-100" aria-label="Alerts">
              <Bell className="size-5" />
              {unread > 0 && <span className="absolute -right-0.5 -top-0.5 flex min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-[11px] font-bold text-white">{unread > 99 ? "99+" : unread}</span>}
            </Link>
          </div>
          {!online && (
            <div className="bg-red-600 px-4 py-1.5 text-center text-xs font-semibold text-white">
              Offline — you can still scan. Add/Remove actions are queued and verified by the server when you reconnect.
            </div>
          )}
        </header>

        <main className={clsx("mx-auto w-full max-w-7xl px-4 pb-28 pt-4 md:px-6 md:pb-10", scanPage && "max-w-3xl")}>{children}</main>
      </div>

      {/* Bottom nav (mobile) */}
      <nav className="safe-bottom fixed inset-x-0 bottom-0 z-40 border-t border-slate-200 bg-white md:hidden no-print">
        <div className="grid h-16 grid-cols-5 items-center">
          <BottomLink href="/" label="Home" icon={<LayoutDashboard className="size-6" />} active={isActive(path, "/")} />
          <BottomLink href="/products" label="Products" icon={<Package className="size-6" />} active={isActive(path, "/products")} />
          <Link href="/scan" className="-mt-7 flex flex-col items-center" aria-label="Scan">
            <span className={clsx("flex size-16 items-center justify-center rounded-full border-4 border-white text-white shadow-lg", scanPage ? "bg-brand-700" : "bg-brand-600")}>
              <ScanLine className="size-8" />
            </span>
            <span className="mt-0.5 text-[11px] font-bold text-brand-700">SCAN</span>
          </Link>
          <BottomLink href="/alerts" label="Alerts" icon={<Bell className="size-6" />} active={isActive(path, "/alerts")} badge={unread} />
          <button onClick={() => setMoreOpen(true)} className="flex flex-col items-center gap-0.5 text-[11px] font-medium text-slate-500">
            <Menu className="size-6" />More
          </button>
        </div>
      </nav>

      <Sheet open={moreOpen} onClose={() => setMoreOpen(false)} title="Menu">
        <div className="grid grid-cols-3 gap-3">
          {items.filter((n) => !["/", "/products", "/scan"].includes(n.href)).map((n) => (
            <Link key={n.href} href={n.href} onClick={() => setMoreOpen(false)}
              className="flex flex-col items-center gap-2 rounded-2xl border border-slate-200 p-3 text-center text-xs font-semibold text-slate-700 active:bg-slate-50">
              <span className="text-brand-600">{n.icon}</span>{n.label}
            </Link>
          ))}
        </div>
        <div className="mt-5 flex items-center justify-between rounded-xl bg-slate-50 p-3 text-sm">
          <div><div className="font-semibold">{profile.name || profile.email}</div><div className="text-xs capitalize text-slate-500">{profile.role}</div></div>
          <Button variant="secondary" size="sm" onClick={signOut} icon={<LogOut className="size-4" />}>Sign out</Button>
        </div>
      </Sheet>
    </div>
  );
}

function BottomLink({ href, label, icon, active, badge }: { href: string; label: string; icon: ReactNode; active: boolean; badge?: number }) {
  return (
    <Link href={href} className={clsx("relative flex flex-col items-center gap-0.5 text-[11px] font-medium", active ? "text-brand-700" : "text-slate-500")}>
      {icon}{label}
      {!!badge && <span className="absolute right-[22%] top-0 flex min-w-4 items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-bold text-white">{badge > 9 ? "9+" : badge}</span>}
    </Link>
  );
}

/** The store this phone works in (stock add/remove happen here). */
function StorePicker() {
  const { usable, active, setActive, loading } = useActiveStore();
  if (loading) return null;
  if (!usable.length) return <span className="truncate rounded-full bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-800" title="Ask an admin to assign your store">No store assigned</span>;
  return (
    <label className="flex min-w-0 max-w-[45vw] shrink items-center gap-1 rounded-full bg-slate-100 py-1 pl-2.5 pr-1 text-xs font-semibold text-slate-700">
      <StoreIcon className="size-4 shrink-0" />
      {usable.length === 1 ? <span className="truncate pr-1.5">{active?.name}</span> : (
        <select aria-label="Active store" value={active?.id ?? ""} onChange={(e) => setActive(e.target.value)}
          className="min-w-0 truncate bg-transparent pr-1 font-semibold outline-none">
          {usable.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      )}
    </label>
  );
}

/** Excel sync indicator for people who manage it (hidden when Excel is not set up). */
function useExcelHealth(enabled: boolean) {
  const { data } = useQuery({
    queryKey: ["excel-status", "bar"], enabled, refetchInterval: 30_000,
    queryFn: async () => {
      const { data, error } = await getSupabase().rpc("excel_status");
      if (error) throw error;
      return data as { enabled: boolean; last_success_at: string | null; last_error: string | null; open_issues: number; rejected_24h: number } | null;
    },
  });
  if (!data?.enabled) return null;
  const stale = !data.last_success_at || Date.now() - new Date(data.last_success_at).getTime() > 15 * 60_000;
  if (data.last_error) return { label: "Excel: error", title: data.last_error, cls: "bg-red-100 text-red-700" };
  if (stale) return { label: "Excel: stale", title: "No successful sync in the last 15 minutes", cls: "bg-amber-100 text-amber-800" };
  if (data.rejected_24h || data.open_issues) return { label: `Excel: ${data.rejected_24h + data.open_issues} to review`, title: "Rejected rows or open issues", cls: "bg-amber-100 text-amber-800" };
  return { label: "Excel synced", title: `Last sync ${new Date(data.last_success_at!).toLocaleString()}`, cls: "bg-emerald-50 text-emerald-700" };
}

/** Wrap pages that need a specific permission (admins always pass). */
export function RequirePermission({ perm, children }: { perm: string | string[]; children: ReactNode }) {
  const { allowed, loading } = useAuth();
  if (loading) return <PageLoader />;
  const keys = Array.isArray(perm) ? perm : [perm];
  if (!keys.some(allowed)) {
    return (
      <div className="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-6 text-center">
        <ShieldCheck className="mx-auto mb-2 size-10 text-slate-300" />
        <h1 className="font-bold">Not allowed</h1>
        <p className="mt-1 text-sm text-slate-500">Your role does not have the permission for this page. Ask an admin.</p>
        <Link href="/" className="mt-4 inline-block font-semibold text-brand-600">Back to dashboard</Link>
      </div>
    );
  }
  return <>{children}</>;
}

/** Wrap admin/manager pages. */
export function RequireRole({ min, children }: { min: Role; children: ReactNode }) {
  const { can, loading } = useAuth();
  if (loading) return <PageLoader />;
  if (!can(min)) {
    return (
      <div className="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-6 text-center">
        <ShieldCheck className="mx-auto mb-2 size-10 text-slate-300" />
        <h1 className="font-bold">Not allowed</h1>
        <p className="mt-1 text-sm text-slate-500">This page requires the <b className="capitalize">{min}</b> role.</p>
        <Link href="/" className="mt-4 inline-block font-semibold text-brand-600">Back to dashboard</Link>
      </div>
    );
  }
  return <>{children}</>;
}
