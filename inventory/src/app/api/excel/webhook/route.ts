import { after } from "next/server";
import { timingSafeEqual } from "node:crypto";
import { createServiceDb, syncOnce } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
export const maxDuration = 60;

const safeEq = (a: string, b: string) => a.length === b.length && timingSafeEqual(Buffer.from(a), Buffer.from(b));

/**
 * Microsoft Graph change notifications for the workbook's drive.
 * 1. Subscription validation: echo validationToken as text/plain within 10 s.
 * 2. Notifications: verify clientState (shared secret), answer 202 at once and
 *    run a sync cycle afterwards. The notification itself is never trusted
 *    for data — the sync re-reads the workbook.
 */
export async function POST(req: Request) {
  const token = new URL(req.url).searchParams.get("validationToken");
  if (token) return new Response(token.slice(0, 1024), { status: 200, headers: { "Content-Type": "text/plain" } });

  let body: { value?: { clientState?: string; subscriptionId?: string }[] };
  try { body = await req.json(); } catch { return new Response(null, { status: 400 }); }
  const db = createServiceDb();
  const { data: conn } = await db.from("excel_connection").select("client_state, subscription_id, enabled").eq("id", 1).single();
  const valid = (body.value ?? []).some((n) => conn?.client_state && n.clientState && safeEq(n.clientState, conn.client_state));
  if (!valid || !conn?.enabled) return new Response(null, { status: 202 });
  after(() => syncOnce("webhook").catch(() => {}));
  return new Response(null, { status: 202 });
}
