import { json, requirePermission } from "@/server/guard";
import { createServiceDb, syncOnce } from "@/server/excel/runtime.mjs";
import { resetPushState } from "@/server/excel/setup.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 60;

/** Rewrites every Inventory row from the database (repairs a damaged sheet). */
export async function POST(req: Request) {
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return g.error;
  await resetPushState(createServiceDb());
  const result = await syncOnce("manual", { force: true });
  return json(result, result.ok === false ? 502 : 200);
}
