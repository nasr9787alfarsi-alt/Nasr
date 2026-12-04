import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { requirePermission } from "@/server/guard";
import { encryptSecret, exchangeCode } from "@/server/excel/auth.mjs";
import { createServiceDb } from "@/server/excel/runtime.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  const url = new URL(req.url);
  const back = (q: string) => NextResponse.redirect(new URL(`/excel?${q}`, req.url));
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return back("error=forbidden");
  const store = await cookies();
  const state = store.get("ms_oauth_state")?.value;
  const verifier = store.get("ms_oauth_verifier")?.value;
  store.delete("ms_oauth_state"); store.delete("ms_oauth_verifier");
  if (url.searchParams.get("error")) return back(`error=${encodeURIComponent(url.searchParams.get("error_description")?.slice(0, 200) ?? "denied")}`);
  if (!state || !verifier || state !== url.searchParams.get("state")) return back("error=invalid_state");
  try {
    const redirectUri = `${process.env.APP_URL?.replace(/\/$/, "") ?? url.origin}/api/excel/callback`;
    const tok = await exchangeCode({ code: url.searchParams.get("code") ?? "", redirectUri, verifier });
    if (!tok.refresh_token) return back("error=no_refresh_token");
    let account: string | null = null;
    try {
      const claims = JSON.parse(Buffer.from(String(tok.id_token).split(".")[1], "base64url").toString());
      account = claims.preferred_username ?? claims.email ?? null;
    } catch { /* no id token */ }
    const db = createServiceDb();
    await db.from("excel_connection").update({ refresh_token_enc: encryptSecret(tok.refresh_token), account, auth_mode: "delegated",
      last_error: null, consecutive_failures: 0, next_attempt_at: null, updated_at: new Date().toISOString() }).eq("id", 1);
    await db.from("audit_log").insert({ actor_id: g.user.id, actor_name: g.user.email, action: "excel.connect", entity: "excel_connection", entity_id: "1",
      summary: `${g.user.email} connected Microsoft account ${account ?? ""}` });
    return back("connected=1");
  } catch (e) {
    return back(`error=${encodeURIComponent(String((e as Error).message).slice(0, 200))}`);
  }
}
