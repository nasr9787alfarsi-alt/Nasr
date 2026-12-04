import { createClient } from "@supabase/supabase-js";
import { timingSafeEqual } from "node:crypto";
import { NextResponse } from "next/server";
import { getServerSupabase } from "@/lib/supabase/server";

/** Checks a permission for the signed-in user (cookie session or Bearer token). */
export async function requirePermission(req: Request, permission: string | null) {
  const auth = req.headers.get("authorization") ?? "";
  const supabase = auth.startsWith("Bearer ") && !isCron(req)
    ? createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, {
        auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: auth } } })
    : await getServerSupabase();
  const token = auth.startsWith("Bearer ") ? auth.slice(7) : undefined;
  const { data: { user } } = await supabase.auth.getUser(token);
  if (!user) return { error: NextResponse.json({ error: "Not signed in" }, { status: 401 }) };
  const { data: ok } = permission
    ? await supabase.rpc("has_permission", { p_key: permission })
    : await supabase.rpc("has_role", { min_role: "employee" });
  if (!ok) return { error: NextResponse.json({ error: "Permission denied" }, { status: 403 }) };
  return { user, supabase };
}

/** Scheduler / worker calls: Authorization: Bearer $CRON_SECRET (constant-time compare). */
export function isCron(req: Request) {
  const secret = process.env.CRON_SECRET;
  const got = req.headers.get("authorization") ?? "";
  if (!secret || secret.length < 16) return false;
  const a = Buffer.from(got), b = Buffer.from(`Bearer ${secret}`);
  return a.length === b.length && timingSafeEqual(a, b);
}

export const json = (body: unknown, status = 200) => NextResponse.json(body, { status, headers: { "Cache-Control": "no-store" } });
