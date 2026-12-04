import { NextResponse } from "next/server";
import { getAdminSupabase, getServerSupabase } from "@/lib/supabase/server";

type Role = "admin" | "manager" | "employee";
const ROLES: Role[] = ["admin", "manager", "employee"];

/**
 * Admin user management (needs SUPABASE_SERVICE_ROLE_KEY on the server).
 *  - admin:   create any role, reset anyone's password
 *  - manager: create employees, reset employees' passwords
 */
export async function POST(req: Request) {
  const supabase = await getServerSupabase();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: "Not signed in" }, { status: 401 });

  const { data: me } = await supabase.from("profiles").select("role, active").eq("id", user.id).single();
  if (!me?.active || (me.role !== "admin" && me.role !== "manager")) {
    return NextResponse.json({ error: "Permission denied" }, { status: 403 });
  }

  const admin = getAdminSupabase();
  if (!admin) {
    return NextResponse.json({ error: "Server is missing SUPABASE_SERVICE_ROLE_KEY. Ask staff to sign up and approve them instead." }, { status: 501 });
  }

  let body: Record<string, unknown>;
  try { body = await req.json(); } catch { return NextResponse.json({ error: "Invalid JSON" }, { status: 400 }); }

  if (body.action === "create") {
    const email = String(body.email ?? "").trim().toLowerCase();
    const password = String(body.password ?? "");
    const name = String(body.name ?? "").trim().slice(0, 120);
    const role = String(body.role ?? "employee") as Role;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return NextResponse.json({ error: "Invalid email" }, { status: 400 });
    if (password.length < 8) return NextResponse.json({ error: "Password must be at least 8 characters" }, { status: 400 });
    if (!ROLES.includes(role)) return NextResponse.json({ error: "Invalid role" }, { status: 400 });
    if (me.role !== "admin" && role !== "employee") return NextResponse.json({ error: "Managers can only create employees" }, { status: 403 });

    const { data, error } = await admin.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { name } });
    if (error || !data.user) return NextResponse.json({ error: error?.message ?? "Could not create user" }, { status: 400 });
    const { error: e2 } = await admin.from("profiles").update({ name, role, active: true }).eq("id", data.user.id);
    if (e2) return NextResponse.json({ error: e2.message }, { status: 500 });
    return NextResponse.json({ id: data.user.id });
  }

  if (body.action === "reset_password") {
    const userId = String(body.userId ?? "");
    const password = String(body.password ?? "");
    if (password.length < 8) return NextResponse.json({ error: "Password must be at least 8 characters" }, { status: 400 });
    const { data: target } = await admin.from("profiles").select("role").eq("id", userId).single();
    if (!target) return NextResponse.json({ error: "User not found" }, { status: 404 });
    if (me.role !== "admin" && target.role !== "employee") return NextResponse.json({ error: "Managers can only manage employees" }, { status: 403 });
    const { error } = await admin.auth.admin.updateUserById(userId, { password });
    if (error) return NextResponse.json({ error: error.message }, { status: 400 });
    return NextResponse.json({ ok: true });
  }

  return NextResponse.json({ error: "Unknown action" }, { status: 400 });
}
