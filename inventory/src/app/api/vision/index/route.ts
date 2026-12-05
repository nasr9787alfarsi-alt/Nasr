import { isCron, json, requirePermission } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { emptyTrash, indexPending } from "@/server/vision/store.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 300;

/**
 * Indexes waiting photos and removes deleted files. Called by a scheduler
 * (Bearer CRON_SECRET) or by a product editor ("Retry indexing").
 * Normally not needed: photos are indexed right after upload, and the
 * worker/daily job picks up anything that was missed.
 */
async function run(req: Request) {
  if (!isCron(req)) {
    const g = await requirePermission(req, "products.edit");
    if ("error" in g) return g.error;
  }
  const db = createServiceDb();
  try {
    const index = await indexPending(db, { limit: 100 });
    const trash = await emptyTrash(db);
    return json({ ok: true, ...index, trash });
  } catch (e) {
    console.error("[vision index]", e);
    return json({ ok: false, error: (e as Error).message }, 500);
  }
}
export const GET = run;
export const POST = run;
