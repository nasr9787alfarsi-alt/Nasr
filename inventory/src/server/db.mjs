import { createClient } from "@supabase/supabase-js";

/** Service-role client (bypasses RLS). Server-only; never sent to browsers. */
export function createServiceDb() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL ?? process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) throw new Error("NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set on the server.");
  return createClient(url, key, { auth: { persistSession: false, autoRefreshToken: false } });
}
