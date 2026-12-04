// Wiring used by the API routes and the background worker (server only).
import { createClient } from "@supabase/supabase-js";
import { GraphClient } from "./graph.mjs";
import { createTokenProvider, decryptSecret, encryptSecret, authMode, msConfigured } from "./auth.mjs";
import { runSyncCycle } from "./engine.mjs";
import { ensureSubscription } from "./setup.mjs";

export { authMode, msConfigured };

export function createServiceDb() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL ?? process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) throw new Error("NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are required for the Excel sync.");
  return createClient(url, key, { auth: { persistSession: false, autoRefreshToken: false } });
}

/** Graph client whose delegated refresh token lives (encrypted) in excel_connection. */
export function createGraph(db, { log } = {}) {
  const getToken = createTokenProvider({
    loadRefreshToken: async () => {
      const { data } = await db.from("excel_connection").select("refresh_token_enc").eq("id", 1).single();
      return data?.refresh_token_enc ? decryptSecret(data.refresh_token_enc) : null;
    },
    saveRefreshToken: async (token) => {
      await db.from("excel_connection").update({ refresh_token_enc: encryptSecret(token) }).eq("id", 1);
    },
  });
  return new GraphClient({ baseUrl: process.env.MS_GRAPH_BASE_URL, getToken, log });
}

export function notificationUrl() {
  const base = process.env.APP_URL?.replace(/\/$/, "");
  return base ? `${base}/api/excel/webhook` : null;
}

let shared = null;
let lastSubscriptionAttempt = 0;
/** One cycle with process-wide reuse of the token cache. */
export async function syncOnce(trigger, { force = false, log = () => {} } = {}) {
  shared ??= (() => { const db = createServiceDb(); return { db, graph: createGraph(db, { log }) }; })();
  const { db, graph } = shared;
  const result = await runSyncCycle({ db, graph, trigger, force, log });
  if (result.ok && Date.now() - lastSubscriptionAttempt > 10 * 60 * 1000) {
    lastSubscriptionAttempt = Date.now();
    try {
      await ensureSubscription({ db, graph, notificationUrl: notificationUrl(), log });
    } catch (e) {
      log(`webhook subscription: ${e.message}`);
    }
  }
  return result;
}
