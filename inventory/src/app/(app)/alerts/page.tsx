"use client";
import clsx from "clsx";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, Bell, CheckCheck, CloudOff, PackageCheck, PackageX, Truck, X } from "lucide-react";
import { Button, Card, EmptyState, LinkButton, PageHeader, PageLoader, StatusBadge } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { getSupabase } from "@/lib/supabase/client";
import { timeAgo } from "@/lib/format";
import { useLowStock, useNotifications } from "@/lib/queries";
import { dismissFailed, getFailed, getQueue, onQueueChange, type QueuedOp } from "@/lib/offline";

export default function AlertsPage() {
  const { profile, allowed } = useAuth();
  const qc = useQueryClient();
  const { data: notes, isLoading } = useNotifications(profile?.id);
  const { data: low = [] } = useLowStock(200);
  const [queue, setQueue] = useState<QueuedOp[]>([]);
  const [failed, setFailed] = useState<QueuedOp[]>([]);

  useEffect(() => {
    const load = async () => { setQueue(await getQueue()); setFailed(await getFailed()); };
    load();
    return onQueueChange(load);
  }, []);

  async function markAll() {
    await getSupabase().rpc("mark_notifications_read", { p_ids: null });
    qc.invalidateQueries({ queryKey: ["notifications"] });
  }
  async function markOne(id: number) {
    await getSupabase().rpc("mark_notifications_read", { p_ids: [id] });
    qc.invalidateQueries({ queryKey: ["notifications"] });
  }
  const unread = notes?.filter((n) => !n.read).length ?? 0;

  return (
    <div className="space-y-4">
      <PageHeader title="Alerts" subtitle="Low stock, out of stock and system notifications" />

      {(failed.length > 0 || queue.length > 0) && (
        <Card title="Offline sync" actions={failed.length > 0 && <Button size="sm" variant="ghost" onClick={() => dismissFailed()}>Clear rejected</Button>}>
          <ul className="space-y-2 text-sm">
            {queue.map((q) => (
              <li key={q.requestId} className="flex items-center gap-2 rounded-xl bg-amber-50 p-3">
                <CloudOff className="size-4 text-amber-600" />
                <span className="flex-1"><b dir="auto">{q.productName}</b> · {q.kind === "add" ? "+" : "−"}{q.quantity} · waiting for connection</span>
              </li>
            ))}
            {failed.map((q) => (
              <li key={q.requestId} className="flex items-center gap-2 rounded-xl bg-red-50 p-3">
                <X className="size-4 text-red-600" />
                <span className="flex-1"><b dir="auto">{q.productName}</b> · {q.kind === "add" ? "+" : "−"}{q.quantity} · <span className="text-red-700">Rejected: {q.error}</span>
                  <span className="block text-xs text-slate-500">Queued {timeAgo(q.queuedAt)} — not applied. Check the product and redo if needed.</span></span>
                <button onClick={() => dismissFailed(q.requestId)} className="text-xs font-semibold text-slate-600 underline">Dismiss</button>
              </li>
            ))}
          </ul>
        </Card>
      )}

      <div className="grid gap-4 lg:grid-cols-2">
        <Card title={`Restock required (${low.length})`} padded={false}>
          {low.length === 0 ? <EmptyState icon={<PackageCheck className="size-10" />} title="Nothing to restock" /> : (
            <ul className="divide-y divide-slate-100">
              {low.map((p) => (
                <li key={p.id} className="flex items-center gap-3 px-4 py-3">
                  {p.status === "out_of_stock" ? <PackageX className="size-5 shrink-0 text-slate-500" /> : <AlertTriangle className={clsx("size-5 shrink-0", p.status === "critical_stock" ? "text-red-500" : "text-amber-500")} />}
                  <Link href={`/products/${p.id}`} className="min-w-0 flex-1">
                    <div className="truncate font-semibold" dir="auto">{p.name}</div>
                    <div className="text-xs text-slate-500">Current: <b>{p.current_stock}</b> · Minimum: {p.minimum_stock}{p.critical_stock > 0 && ` · Critical: ${p.critical_stock}`}{p.supplier_name && ` · ${p.supplier_name}`}</div>
                  </Link>
                  <StatusBadge status={p.status} className="hidden sm:inline-flex" />
                  {allowed("restock.manage") && <LinkButton href={`/restock/new?product=${p.id}`} size="sm" icon={<Truck className="size-4" />}>Restock</LinkButton>}
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card title="Notifications" actions={unread > 0 && <Button size="sm" variant="ghost" icon={<CheckCheck className="size-4" />} onClick={markAll}>Mark all read</Button>} padded={false}>
          {isLoading ? <PageLoader /> : !notes?.length ? <EmptyState icon={<Bell className="size-10" />} title="No notifications" /> : (
            <ul className="divide-y divide-slate-100">
              {notes.map((n) => (
                <li key={n.id} className={clsx("flex gap-3 px-4 py-3", !n.read && "bg-brand-50/50")} onClick={() => !n.read && markOne(n.id)}>
                  <span className="text-xl">{n.kind === "out_of_stock" ? "⚫" : n.kind === "critical_stock" ? "🔴" : n.kind === "low_stock" ? "🟡" : n.kind === "restock_received" ? "📦" : n.kind === "expiry" ? "⏰" : n.kind === "excel_sync" ? "📊" : "🔔"}</span>
                  <div className="min-w-0 flex-1">
                    <div className={clsx("text-sm", !n.read && "font-semibold")} dir="auto">
                      {n.product_id ? <Link href={`/products/${n.product_id}`}>{n.title}</Link> : n.title}
                    </div>
                    {n.body && <div className="text-sm text-slate-500">{n.body}</div>}
                    <div className="text-xs text-slate-400">{timeAgo(n.created_at)}</div>
                  </div>
                  {!n.read && <span className="mt-1.5 size-2 shrink-0 rounded-full bg-brand-600" />}
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </div>
  );
}
