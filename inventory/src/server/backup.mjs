// Automated backups: every business table is exported (paged, consistent per
// table) to a gzipped JSON file in the private "backups" storage bucket.
// Old files are removed after settings.backup_retention_days.
import { gzipSync } from "node:zlib";

export const BACKUP_TABLES = [
  "settings", "profiles", "permission_defs", "role_permissions", "categories", "locations", "suppliers", "products",
  "stock_levels", "stock_movements", "restock_orders", "restock_items", "stock_counts", "stock_count_lines", "stock_count_scans",
  "expiry_alerts", "notifications", "audit_log", "excel_transactions", "excel_issues",
  "product_images", "vision_reviews", // photo records; the photo files themselves stay in the private bucket
];
const ORDER = { stock_movements: "id", audit_log: "id", notifications: "id", excel_issues: "id", stock_count_scans: "id" };

async function dumpTable(db, table) {
  const rows = [];
  for (let from = 0; ; from += 1000) {
    let q = db.from(table).select("*").range(from, from + 999);
    if (ORDER[table]) q = q.order(ORDER[table]);
    const { data, error } = await q;
    if (error) throw new Error(`${table}: ${error.message}`);
    rows.push(...data);
    if (data.length < 1000) return rows;
  }
}

export async function runBackup(db, { triggeredBy = "cron" } = {}) {
  const { data: run, error: runErr } = await db.from("backup_runs").insert({ triggered_by: triggeredBy }).select("id").single();
  if (runErr) throw new Error(runErr.message);
  try {
    const tables = {}, counts = {};
    for (const t of BACKUP_TABLES) { tables[t] = await dumpTable(db, t); counts[t] = tables[t].length; }
    const now = new Date();
    const body = gzipSync(Buffer.from(JSON.stringify({ format: "inventory-backup", version: 1, created_at: now.toISOString(), tables })));
    const path = `${now.toISOString().slice(0, 7)}/backup-${now.toISOString().replace(/[:.]/g, "-")}.json.gz`;
    const { error: upErr } = await db.storage.from("backups").upload(path, body, { contentType: "application/gzip", upsert: false });
    if (upErr) throw new Error(`upload: ${upErr.message}`);
    await db.from("backup_runs").update({ finished_at: new Date().toISOString(), ok: true, path, size_bytes: body.length, row_counts: counts }).eq("id", run.id);
    const removed = await pruneBackups(db);
    return { ok: true, id: run.id, path, size: body.length, counts, removed };
  } catch (e) {
    await db.from("backup_runs").update({ finished_at: new Date().toISOString(), ok: false, error: String(e.message ?? e).slice(0, 1000) }).eq("id", run.id);
    return { ok: false, id: run.id, error: String(e.message ?? e) };
  }
}

/** Deletes successful backups older than the retention period (always keeps the newest 3). */
export async function pruneBackups(db) {
  const { data: s } = await db.from("settings").select("backup_retention_days").eq("id", 1).single();
  const days = s?.backup_retention_days ?? 30;
  const cutoff = new Date(Date.now() - days * 86400_000).toISOString();
  const { data: keep } = await db.from("backup_runs").select("id").eq("ok", true).not("path", "is", null).order("started_at", { ascending: false }).limit(3);
  const keepIds = new Set((keep ?? []).map((r) => r.id));
  const { data: old } = await db.from("backup_runs").select("id, path").eq("ok", true).not("path", "is", null).lt("started_at", cutoff);
  const doomed = (old ?? []).filter((r) => !keepIds.has(r.id));
  if (!doomed.length) return 0;
  const { error } = await db.storage.from("backups").remove(doomed.map((r) => r.path));
  if (error) return 0;
  await db.from("backup_runs").update({ path: null, error: "removed by retention policy" }).in("id", doomed.map((r) => r.id));
  return doomed.length;
}
