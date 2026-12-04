import { cookies } from "next/headers";
import { randomBytes } from "node:crypto";
import { NextResponse } from "next/server";
import { requirePermission } from "@/server/guard";
import { authorizeUrl, pkcePair } from "@/server/excel/auth.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Starts delegated Microsoft sign-in (OAuth 2.0 code flow + PKCE). */
export async function GET(req: Request) {
  const g = await requirePermission(req, "excel.manage");
  if (g.error) return g.error;
  if (!process.env.MS_CLIENT_ID || !process.env.MS_CLIENT_SECRET || !process.env.EXCEL_TOKEN_ENCRYPTION_KEY) {
    return NextResponse.redirect(new URL("/excel?error=not_configured", req.url));
  }
  const { verifier, challenge } = pkcePair();
  const state = randomBytes(24).toString("base64url");
  const store = await cookies();
  const opts = { httpOnly: true, secure: new URL(req.url).protocol === "https:", sameSite: "lax" as const, path: "/api/excel", maxAge: 600 };
  store.set("ms_oauth_state", state, opts);
  store.set("ms_oauth_verifier", verifier, opts);
  const redirectUri = `${process.env.APP_URL?.replace(/\/$/, "") ?? new URL(req.url).origin}/api/excel/callback`;
  return NextResponse.redirect(authorizeUrl({ redirectUri, state, challenge }));
}
