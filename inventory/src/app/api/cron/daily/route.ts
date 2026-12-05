import { isCron, json } from "@/server/guard";
import { runBackup } from "@/server/backup.mjs";
import { createServiceDb } from "@/server/excel/runtime.mjs";
import { emptyTrash, indexPending } from "@/server/vision/store.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 300;

/** Daily job (Vercel Cron or any scheduler with Bearer CRON_SECRET): backup + expiry scan. */
export async function GET(req: Request) {
  if (!isCron(req)) return json({ error: "Unauthorized" }, 401);
  const db = createServiceDb();
  const backup = await runBackup(db, { triggeredBy: "cron" });
  const { data: expiry, error } = await db.rpc("expiry_scan");
  // Keep the sync log small: runs older than 30 days are summarized by the backups.
  await db.from("excel_sync_runs").delete().lt("started_at", new Date(Date.now() - 30 * 86400_000).toISOString());
  // Image search: index anything missed, remove files of deleted photos.
  const vision = await indexPending(db, { limit: 500 }).then(async (r) => ({ ...r, trash: await emptyTrash(db) }))
    .catch((e: Error) => ({ error: e.message }));
  return json({ backup, expiry: error ? { error: error.message } : expiry, vision }, backup.ok ? 200 : 500);
}
