import { json, requirePermission } from "@/server/guard";
import { runBackup } from "@/server/backup.mjs";
import { createServiceDb } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 300;

export async function POST(req: Request) {
  const g = await requirePermission(req, "backups.manage");
  if (g.error) return g.error;
  const db = createServiceDb();
  const result = await runBackup(db, { triggeredBy: g.user.email ?? g.user.id });
  await db.from("audit_log").insert({ actor_id: g.user.id, actor_name: g.user.email, action: "backup.run", entity: "backup_runs",
    entity_id: String(result.id), summary: `${g.user.email} ran a manual backup (${result.ok ? "ok" : "failed"})` });
  return json(result, result.ok ? 200 : 500);
}
