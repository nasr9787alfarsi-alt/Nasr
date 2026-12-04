import { isCron, json, requirePermission } from "@/server/guard";
import { syncOnce } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 60;

/** Manual "Sync now" (excel.manage) or scheduler (Bearer CRON_SECRET). */
async function handle(req: Request) {
  const cron = isCron(req);
  if (!cron) {
    const g = await requirePermission(req, "excel.manage");
    if (g.error) return g.error;
  }
  try {
    const result = await syncOnce(cron ? "cron" : "manual", { force: !cron });
    return json(result, result.ok === false ? 502 : 200);
  } catch (e) {
    return json({ ok: false, error: String((e as Error).message ?? e) }, 500);
  }
}
export const GET = handle;
export const POST = handle;
