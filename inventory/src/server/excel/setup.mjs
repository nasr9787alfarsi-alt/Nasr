// Workbook creation and Graph change-notification subscriptions.
import crypto from "node:crypto";
import { buildTemplate } from "./template.mjs";

const XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

function must({ data, error }, what) {
  if (error) throw new Error(`${what}: ${error.message}`);
  return data;
}

const encodePath = (p) => p.split("/").filter(Boolean).map(encodeURIComponent).join("/");

/**
 * Generates the template and uploads it (never overwrites: Graph renames on conflict).
 * @param {{ db: any, graph: import('./graph.mjs').GraphClient, path?: string, driveId?: string | null, companyName?: string, account?: string | null, authMode?: string }} o
 */
export async function createWorkbook(o) {
  const lists = must(await o.db.rpc("excel_lists"), "lists");
  const buf = await buildTemplate({ companyName: o.companyName, lists });
  const path = encodePath(o.path || "Inventory/Inventory Sync.xlsx");
  const base = o.driveId ? `/drives/${encodeURIComponent(o.driveId)}` : "/me/drive";
  const item = await o.graph.request("PUT", `${base}/root:/${path}:/content?@microsoft.graph.conflictBehavior=rename`, { raw: buf, contentType: XLSX });
  must(await o.db.from("excel_connection").update({
    enabled: true,
    auth_mode: o.authMode ?? null,
    account: o.account ?? null,
    drive_id: item.parentReference?.driveId ?? o.driveId,
    item_id: item.id,
    workbook_name: item.name,
    web_url: item.webUrl,
    lists_hash: null,
    last_error: null,
    consecutive_failures: 0,
    next_attempt_at: null,
    last_full_check_at: null,
    subscription_id: null,
    subscription_expires_at: null,
    updated_at: new Date().toISOString(),
  }).eq("id", 1), "save connection");
  // Fresh sheet: everything must be pushed again.
  must(await o.db.from("excel_product_state").update({ pushed_version: 0, pushed: null }).gte("pushed_version", 0), "reset push state");
  return item;
}

/** Forces a full rewrite of the Inventory sheet at the next cycle. */
export async function resetPushState(db) {
  must(await db.from("excel_product_state").update({ pushed_version: 0, pushed: null }).gte("pushed_version", 0), "reset push state");
}

/**
 * Creates or renews the Graph webhook that tells us when the workbook changes.
 * Needs a public HTTPS URL (APP_URL). Safe to call every cycle: only acts
 * when the subscription is missing or expires within a day.
 */
export async function ensureSubscription({ db, graph, notificationUrl, log = () => {} }) {
  if (!notificationUrl || !notificationUrl.startsWith("https://")) return { skipped: "no_public_https_url" };
  const conn = must(await db.from("excel_connection").select("*").eq("id", 1).single(), "connection");
  if (!conn.enabled || !conn.drive_id) return { skipped: "not_configured" };
  const soon = Date.now() + 24 * 3600 * 1000;
  const expiration = new Date(Date.now() + 2.5 * 24 * 3600 * 1000).toISOString();
  if (conn.subscription_id && conn.subscription_expires_at && new Date(conn.subscription_expires_at).getTime() > soon) return { ok: true, renewed: false };
  if (conn.subscription_id) {
    try {
      const s = await graph.patch(`/subscriptions/${encodeURIComponent(conn.subscription_id)}`, { expirationDateTime: expiration }, { retry: false });
      must(await db.from("excel_connection").update({ subscription_expires_at: s.expirationDateTime }).eq("id", 1), "save subscription");
      return { ok: true, renewed: true };
    } catch (e) {
      log(`subscription renew failed, recreating: ${e.message}`);
    }
  }
  const clientState = crypto.randomBytes(24).toString("base64url");
  const s = await graph.post("/subscriptions", {
    changeType: "updated",
    notificationUrl,
    resource: `/drives/${conn.drive_id}/root`,
    expirationDateTime: expiration,
    clientState,
  }, { retry: false });
  must(await db.from("excel_connection").update({
    subscription_id: s.id, subscription_expires_at: s.expirationDateTime, client_state: clientState,
  }).eq("id", 1), "save subscription");
  return { ok: true, created: true };
}

export async function deleteSubscription({ db, graph }) {
  const conn = must(await db.from("excel_connection").select("subscription_id").eq("id", 1).single(), "connection");
  if (conn.subscription_id) await graph.delete(`/subscriptions/${encodeURIComponent(conn.subscription_id)}`, { retry: false }).catch(() => {});
  must(await db.from("excel_connection").update({ subscription_id: null, subscription_expires_at: null, client_state: null }).eq("id", 1), "clear subscription");
}
