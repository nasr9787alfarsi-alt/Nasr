import { json, requirePermission } from "@/server/guard";
import { createServiceDb } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Short-lived signed download link for one backup file. */
export async function GET(req: Request) {
  const g = await requirePermission(req, "backups.manage");
  if (g.error) return g.error;
  const id = Number(new URL(req.url).searchParams.get("id"));
  if (!Number.isInteger(id)) return json({ error: "id required" }, 400);
  const db = createServiceDb();
  const { data: run } = await db.from("backup_runs").select("path").eq("id", id).single();
  if (!run?.path) return json({ error: "Backup file not available" }, 404);
  const { data, error } = await db.storage.from("backups").createSignedUrl(run.path, 120, { download: true });
  if (error || !data) return json({ error: error?.message ?? "failed" }, 500);
  await db.from("audit_log").insert({ actor_id: g.user.id, actor_name: g.user.email, action: "backup.download", entity: "backup_runs",
    entity_id: String(id), summary: `${g.user.email} downloaded backup ${run.path}` });
  return json({ url: data.signedUrl });
}
