#!/usr/bin/env node
// Long-running Excel sync worker (alternative to per-minute cron on hosts
// without it). Runs a cycle every EXCEL_POLL_SECONDS (default 15) and
// immediately whenever the app asks for one (excel_connection.sync_requested_at,
// set automatically by every stock movement). Idle cycles cost one database
// query and no Microsoft Graph call.
// Safe to run several copies: cycles are serialized by the database lease.
//
//   node --env-file=.env.local scripts/excel-worker.mjs
import { createServiceDb, syncOnce } from "../src/server/excel/runtime.mjs";

const POLL_MS = Math.max(5, Number(process.env.EXCEL_POLL_SECONDS ?? 15)) * 1000;
const db = createServiceDb();
let stopping = false;
for (const sig of ["SIGINT", "SIGTERM"]) process.on(sig, () => { stopping = true; console.log(`${sig}: finishing current cycle…`); });

const log = (m) => console.log(new Date().toISOString(), m);
let lastRun = 0;
let lastRequest = null;

while (!stopping) {
  let requested = false;
  try {
    const { data } = await db.from("excel_connection").select("sync_requested_at").eq("id", 1).single();
    if (data?.sync_requested_at && data.sync_requested_at !== lastRequest) { requested = lastRequest !== null; lastRequest = data.sync_requested_at; }
  } catch { /* database unreachable — the cycle below reports it */ }
  if (requested || Date.now() - lastRun >= POLL_MS) {
    lastRun = Date.now();
    try {
      const r = await syncOnce(requested ? "nudge" : "poll", { log });
      if (r.ok) {
        const s = r.stats;
        if (!r.idle && (s.history_appended || s.history_repaired || s.pushed || s.added_rows || s.reports_written || s.applied || s.rejected || s.reverted)) {
          log(`sync ok: ${s.history_appended} new movements${s.history_repaired ? `, ${s.history_repaired} history rows repaired` : ""}, ${s.pushed + s.added_rows} items, ${s.reports_written} report tables` +
            `${s.applied || s.rejected ? `, Excel input ${s.applied} applied / ${s.rejected} rejected` : ""} (${s.duration_ms} ms, ${s.graph_requests} Graph calls)`);
        }
      } else if (r.skipped && r.skipped !== "busy" && r.skipped !== "not_configured") log(`skipped: ${r.skipped}`);
      else if (r.ok === false) log(`sync failed: ${r.error}`);
    } catch (e) {
      log(`cycle error: ${e.message}`);
    }
  }
  await new Promise((r) => setTimeout(r, 2000));
}
process.exit(0);
