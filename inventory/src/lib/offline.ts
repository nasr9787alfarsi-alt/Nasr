"use client";
/**
 * Offline queue for ADD / REMOVE only.
 *
 * Safety rules (stock integrity first):
 *  - Queued operations keep their original request id -> replay is idempotent.
 *  - The server re-validates everything on sync. A removal that is no longer
 *    possible (e.g. someone else took the last unit) is REJECTED, never
 *    forced, and is shown to the user in the sync-issues list.
 *  - Transfers, adjustments, receiving and product creation are online-only.
 */
import { get, set } from "idb-keyval";
import { runStockOp, type StockOp } from "./stock";

export interface QueuedOp extends StockOp {
  productName: string;
  queuedAt: string;
  userId: string;
  error?: string;
  attempts?: number;
}

const KEY = "inv.offline-queue";
const FAILED_KEY = "inv.offline-failed";
type Listener = () => void;
const listeners = new Set<Listener>();
let syncing = false;

export const onQueueChange = (l: Listener) => { listeners.add(l); return () => { listeners.delete(l); }; };
const emit = () => listeners.forEach((l) => l());

export async function getQueue(): Promise<QueuedOp[]> { return (await get(KEY)) ?? []; }
export async function getFailed(): Promise<QueuedOp[]> { return (await get(FAILED_KEY)) ?? []; }

export async function enqueue(op: QueuedOp) {
  const q = await getQueue();
  if (q.some((x) => x.requestId === op.requestId)) return;
  q.push(op);
  await set(KEY, q);
  emit();
}

export async function dismissFailed(requestId?: string) {
  const f = await getFailed();
  await set(FAILED_KEY, requestId ? f.filter((x) => x.requestId !== requestId) : []);
  emit();
}

/** Push queued ops to the server in order. Safe to call repeatedly. */
export async function syncQueue(currentUserId: string | undefined): Promise<{ synced: number; failed: number }> {
  if (syncing || typeof navigator !== "undefined" && !navigator.onLine) return { synced: 0, failed: 0 };
  syncing = true;
  let synced = 0, failed = 0;
  try {
    let q = await getQueue();
    while (q.length) {
      const op = q[0];
      if (op.userId !== currentUserId) {
        // Never replay another user's queued actions under this account.
        q = q.slice(1);
        await set(KEY, q);
        continue;
      }
      try {
        await runStockOp({ ...op, clientTime: op.queuedAt });
        synced++;
      } catch (e) {
        const err = e as { offline?: boolean; message?: string };
        if (err.offline) break; // still offline — keep it queued
        failed++;
        const f = await getFailed();
        f.push({ ...op, error: err.message ?? "Rejected by server" });
        await set(FAILED_KEY, f);
      }
      q = (await getQueue()).filter((x) => x.requestId !== op.requestId);
      await set(KEY, q);
      emit();
    }
  } finally {
    syncing = false;
    emit();
  }
  return { synced, failed };
}
