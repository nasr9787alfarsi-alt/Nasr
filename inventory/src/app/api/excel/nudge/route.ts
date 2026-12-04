import { after } from "next/server";
import { json, requirePermission } from "@/server/guard";
import { createServiceDb, syncOnce } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 60;

/** Called by the app after a stock change: push it to Excel within seconds. */
export async function POST(req: Request) {
  const g = await requirePermission(req, null);
  if (g.error) return g.error;
  await g.supabase.rpc("excel_request_sync");
  if (!process.env.SUPABASE_SERVICE_ROLE_KEY) return json({ queued: false });
  const db = createServiceDb();
  const { data } = await db.from("excel_connection").select("enabled, last_run_at, lease_until").eq("id", 1).single();
  if (!data?.enabled) return json({ queued: false, reason: "excel_disabled" });
  const busy = data.lease_until && new Date(data.lease_until) > new Date();
  const recent = data.last_run_at && Date.now() - new Date(data.last_run_at).getTime() < 3000;
  if (!busy && !recent) after(() => syncOnce("nudge").catch(() => {}));
  return json({ queued: true });
}
