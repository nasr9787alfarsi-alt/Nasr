import { json, requirePermission } from "@/server/guard";
import { createGraph, createServiceDb } from "@/server/excel/runtime.mjs";
import { deleteSubscription } from "@/server/excel/setup.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Stops syncing and forgets the Microsoft token. The workbook itself is kept. */
export async function POST(req: Request) {
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return g.error;
  const db = createServiceDb();
  await deleteSubscription({ db, graph: createGraph(db) }).catch(() => {});
  await db.from("excel_connection").update({ enabled: false, refresh_token_enc: null, account: null, updated_at: new Date().toISOString() }).eq("id", 1);
  await db.from("audit_log").insert({ actor_id: g.user.id, actor_name: g.user.email, action: "excel.disconnect", entity: "excel_connection", entity_id: "1",
    summary: `${g.user.email} disconnected the Excel integration` });
  return json({ ok: true });
}
