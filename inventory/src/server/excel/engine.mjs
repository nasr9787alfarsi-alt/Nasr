// Database → Excel reporting sync (the database is the only source of truth).
//
// One cycle (guarded by a database lease so only one runs at a time):
//   0. Idle check in the database: nothing changed → no Microsoft call at all.
//   1. (Only if an admin turned Excel input on) Stock Transactions / New
//      Products: claim, apply exactly once, write ✅/❌ back.
//   2. Inventory: push app changes incl. last added / last removed; revert
//      edits typed into Excel (threshold edits only if allowed).
//   3. Reports (store summary, stock by store, low & out of stock): rewritten
//      only when their content changed (hash), verified on the full check.
//   4. Transaction History: append-only by Movement ID. Duplicate-safe (the
//      sheet's ID column is compared before writing) and self-repairing
//      (missing / extra / out-of-order rows are rewritten from the first
//      difference, e.g. after a failed cycle or a late-committing movement).
// Any failure leaves the database untouched; the next cycle retries and
// catches up from the database (with backoff).
import crypto from "node:crypto";
import { Workbook, GraphError, colLetter } from "./graph.mjs";
import {
  SHEETS, TABLES, INV, INV_OPTIONAL, TX, NP, STATUS_FORMULA, MARK, LIST_ROWS, SUM, SBS, LOW, HIST, statusText,
} from "./layout.mjs";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const INCOMPLETE_AFTER_S = 90;
const FULL_CHECK_EVERY_MS = 5 * 60 * 1000;
const HISTORY_PAGE = 2000;
const WRITE_CHUNK = 500;
export const DEFAULT_TIME_ZONE = "Asia/Muscat";

const KINDS = {
  stock: {
    table: TABLES.transactions,
    apply: "excel_apply_stock",
    id: TX.id, status: TX.status, processedAt: TX.processedAt, date: TX.date,
    fields: { code: TX.code, type: TX.type, quantity: TX.quantity, location: TX.location, reference: TX.reference,
      notes: TX.notes, submitted_by: TX.submittedBy },
    required: { code: TX.code, type: TX.type, quantity: TX.quantity },
  },
  product: {
    table: TABLES.newProducts,
    apply: "excel_apply_product",
    id: NP.id, status: NP.status, processedAt: NP.processedAt, date: null,
    fields: { name: NP.name, barcode: NP.barcode, part_number: NP.partNumber, category: NP.category, location: NP.location,
      initial_quantity: NP.initialQuantity, minimum_stock: NP.minimum, critical_stock: NP.critical, unit: NP.unit,
      supplier: NP.supplier, submitted_by: NP.submittedBy },
    required: { name: NP.name },
  },
};

// ------------------------------------------------------------- helpers ----
export const cellText = (v) => (v === null || v === undefined ? "" : typeof v === "string" ? v.trim() : String(v));
const fp = (obj) => crypto.createHash("sha1").update(JSON.stringify(obj)).digest("hex");
const chunk = (arr, n) => Array.from({ length: Math.ceil(arr.length / n) }, (_, i) => arr.slice(i * n, i * n + n));
/**
 * Strings Excel would reinterpret are written as literal text (leading
 * apostrophe, which Excel does not store): formulas (= + - @), dates/times
 * (kept as "yyyy-mm-dd hh:mm" Oman time, so they read back unchanged and sort
 * correctly) and digit-only codes such as barcodes (leading zeros kept).
 */
const safeText = (s) => (typeof s === "string" && (/^[=+\-@]/.test(s) || /^\d{4}-\d{2}-\d{2}/.test(s) || /^\d[\d\s]*$/.test(s)) ? `'${s}` : s);

function must({ data, error }, what) {
  if (error) throw Object.assign(new Error(`${what}: ${error.message}`), { db: true });
  return data;
}

function excelDate(v) {
  if (typeof v === "number" && v > 20000 && v < 80000) {
    const ms = Math.round((v - 25569) * 86400 * 1000);
    return new Date(ms).toISOString().replace("T", " ").slice(0, 16);
  }
  return cellText(v);
}

export function formatTime(d, timeZone = "UTC") {
  return new Intl.DateTimeFormat("sv-SE", { timeZone, year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }).format(new Date(d));
}

function headerMap(values, table) {
  const map = new Map();
  (values[0] ?? []).forEach((h, i) => map.set(cellText(h), i));
  return { map, col: (name) => {
    const i = map.get(name);
    if (i === undefined) throw Object.assign(new Error(`Column "${name}" is missing from table ${table}. Do not rename or delete header cells.`), { layout: true });
    return i;
  } };
}

/** Writes several cells of one row, grouping contiguous columns into one request. */
async function writeCells(wb, sheet, startCol, rowNumber, cells) {
  const cols = [...cells.keys()].sort((a, b) => a - b);
  let i = 0;
  while (i < cols.length) {
    let j = i;
    while (j + 1 < cols.length && cols[j + 1] === cols[j] + 1) j++;
    const from = cols[i], to = cols[j];
    const values = [cols.slice(i, j + 1).map((c) => cells.get(c))];
    await wb.writeRange(sheet, `${colLetter(startCol + from)}${rowNumber}:${colLetter(startCol + to)}${rowNumber}`, { values });
    i = j + 1;
  }
}

// ---------------------------------------------------------------- cycle ---
/**
 * @param {object} ctx
 * @param {import('@supabase/supabase-js').SupabaseClient} ctx.db  service-role client
 * @param {import('./graph.mjs').GraphClient} ctx.graph
 * @param {string} [ctx.trigger]
 * @param {string} [ctx.owner]
 * @param {string} [ctx.timeZone]
 * @param {(m: string) => void} [ctx.log]
 * @param {boolean} [ctx.force]  ignore backoff / disabled-state timing
 * @param {(stage: string) => void | Promise<void>} [ctx.hook]  test hook (failure injection)
 */
export async function runSyncCycle(ctx) {
  const { db, graph } = ctx;
  const log = ctx.log ?? (() => {});
  const owner = ctx.owner ?? `sync-${process.pid}-${crypto.randomUUID().slice(0, 8)}`;
  const trigger = ctx.trigger ?? "manual";
  const tz = ctx.timeZone ?? process.env.EXCEL_TIMEZONE ?? DEFAULT_TIME_ZONE;
  const hook = ctx.hook ?? (() => {});

  const conn = must(await db.from("excel_connection").select("*").eq("id", 1).single(), "load connection");
  if (!conn.enabled || !conn.item_id || !conn.drive_id) return { skipped: "not_configured" };
  if (!ctx.force && conn.next_attempt_at && new Date(conn.next_attempt_at) > new Date()) {
    return { skipped: "backoff", next_attempt_at: conn.next_attempt_at };
  }
  const fullCheck = trigger === "manual" || trigger === "setup" || !conn.last_success_at ||
    Date.now() - new Date(conn.last_full_check_at ?? 0).getTime() > FULL_CHECK_EVERY_MS;

  // ---- 0. idle check: no Graph calls and no run record when nothing changed --
  const work = must(await db.rpc("excel_pending_work"), "pending work");
  const idle = !fullCheck && !conn.inbox_enabled && !conn.last_error && trigger !== "webhook"
    && Number(work.dirty_products) === 0
    && Number(work.max_movement_id) === Number(conn.history_cursor)
    && Number(work.history_count_upto) === Number(conn.history_rows);
  if (idle) {
    const now = new Date().toISOString();
    must(await db.from("excel_connection").update({ last_run_at: now, last_success_at: now }).eq("id", 1), "heartbeat");
    return { ok: true, idle: true, stats: { graph_requests: 0 } };
  }

  const leased = must(await db.rpc("excel_lease_acquire", { p_owner: owner, p_seconds: 180 }), "lease");
  if (!leased) return { skipped: "busy" };

  const run = must(await db.from("excel_sync_runs").insert({ trigger }).select().single(), "start run");
  const stats = { applied: 0, rejected: 0, claimed: 0, products_created: 0, pushed: 0, added_rows: 0, removed_rows: 0,
    thresholds_applied: 0, reverted: 0, status_written: 0, issues: 0, graph_requests: 0,
    reports_written: 0, history_appended: 0, history_repaired: 0 };
  const started = Date.now();
  const startRequests = graph.requests;
  const wb = new Workbook(graph, { driveId: conn.drive_id, itemId: conn.item_id });
  const issues = [];
  const issue = (kind, message, extra = {}) => issues.push({ kind, message, severity: extra.severity ?? "warning",
    product_id: extra.product_id ?? null, transaction_id: extra.transaction_id ?? null, details: extra.details ?? null });

  try {
    await wb.openSession();
    await hook("session");
    const layoutGuard = async (fn) => {
      try { await fn(); } catch (e) {
        if (e.layout) return issue("layout", e.message, { severity: "error" });
        if (e instanceof GraphError && e.status === 404 && /not ?found/i.test(e.code)) {
          return issue("layout", `A sheet or table is missing from the workbook (${e.message}). Recreate the workbook from the Excel page.`, { severity: "error" });
        }
        throw e;
      }
    };

    if (conn.inbox_enabled) {
      for (const kind of ["stock", "product"]) await layoutGuard(() => processInbox({ db, wb, kind, conn, stats, issue, tz, hook, fullCheck, log }));
    }
    await layoutGuard(() => reconcileInventory({ db, wb, conn, stats, issue, tz, hook, log }));
    const hashes = { ...(conn.report_hashes ?? {}) };
    await layoutGuard(() => syncReports({ db, wb, conn, stats, tz, fullCheck, hashes, hook }));
    await layoutGuard(() => syncHistory({ db, wb, conn, stats, tz, fullCheck, hook, log }));
    if (conn.inbox_enabled) await layoutGuard(() => syncLists({ db, wb, conn }));
    await wb.closeSession();

    stats.graph_requests = graph.requests - startRequests;
    stats.duration_ms = Date.now() - started;
    stats.issues = issues.length;
    if (issues.length) must(await db.from("excel_issues").insert(issues), "issues");
    must(await db.from("excel_connection").update({
      last_run_at: new Date().toISOString(), last_success_at: new Date().toISOString(), last_error: null,
      consecutive_failures: 0, next_attempt_at: null, updated_at: new Date().toISOString(),
      ...(fullCheck ? { last_full_check_at: new Date().toISOString() } : {}),
    }).eq("id", 1), "connection status");
    must(await db.from("excel_sync_runs").update({ finished_at: new Date().toISOString(), ok: true, stats }).eq("id", run.id), "finish run");
    return { ok: true, stats };
  } catch (e) {
    await wb.closeSession().catch(() => {});
    const failures = (conn.consecutive_failures ?? 0) + 1;
    const delayS = Math.min(15 * 2 ** (failures - 1), 600);
    const authFailure = e instanceof GraphError && (e.status === 401 || e.status === 403) || e?.code === "not_connected" || e?.code === "invalid_grant";
    const message = authFailure
      ? `Microsoft authorization failed — reconnect the Microsoft account / check the app permissions. (${e.message})`
      : e instanceof GraphError && e.status === 404
        ? `Workbook not found (deleted or moved?). Recreate it from the Excel page. (${e.message})`
        : String(e?.message ?? e);
    log(`sync failed: ${message}`);
    stats.graph_requests = graph.requests - startRequests;
    stats.duration_ms = Date.now() - started;
    if (issues.length) await db.from("excel_issues").insert(issues);
    await db.from("excel_connection").update({
      last_run_at: new Date().toISOString(), last_error: message, last_error_at: new Date().toISOString(),
      consecutive_failures: failures, next_attempt_at: new Date(Date.now() + delayS * 1000).toISOString(),
      updated_at: new Date().toISOString(),
    }).eq("id", 1);
    if (failures === 3 || authFailure && failures === 1) {
      await db.from("notifications").insert({ kind: "excel_sync", title: "Excel sync is failing", body: message.slice(0, 500) });
    }
    await db.from("excel_sync_runs").update({ finished_at: new Date().toISOString(), ok: false, stats, error: message }).eq("id", run.id);
    return { ok: false, error: message, stats };
  } finally {
    await db.rpc("excel_lease_release", { p_owner: owner });
  }
}

// ------------------------------------------------------------- inboxes ----
function parseRows(t, kind) {
  const K = KINDS[kind];
  const h = headerMap(t.values, K.table);
  const cId = h.col(K.id), cStatus = h.col(K.status), cProc = h.col(K.processedAt);
  const cDate = K.date ? h.col(K.date) : null;
  const fieldCols = Object.fromEntries(Object.entries(K.fields).map(([k, name]) => [k, h.col(name)]));
  return t.values.slice(1).map((row, i) => {
    const raw = {};
    for (const [k, c] of Object.entries(fieldCols)) {
      const v = row[c];
      raw[k] = typeof v === "number" ? v : cellText(v);
    }
    const norm = Object.fromEntries(Object.entries(raw).map(([k, v]) => [k, cellText(v)]));
    const empty = Object.values(norm).every((v) => v === "");
    const missing = Object.entries(K.required).filter(([k]) => norm[k] === "").map(([, label]) => label);
    if (cDate !== null) raw.date = excelDate(row[cDate]);
    return {
      rowNumber: t.startRow + 1 + i,
      id: cellText(row[cId]), status: cellText(row[cStatus]), processedAt: cellText(row[cProc]),
      date: cDate !== null ? cellText(row[cDate]) : null,
      raw, fingerprint: fp(norm), empty, missing,
    };
  }).map((r) => ({ ...r, cols: { id: cId, status: cStatus, processedAt: cProc, date: cDate } }));
}

function statusFor(rec, edited) {
  const base = rec.status === "applied" ? `${MARK.applied} Applied — ${rec.message ?? ""}`
    : rec.status === "rejected" ? `${MARK.rejected} Rejected — ${rec.message ?? ""}`
    : `${MARK.processing} Processing…`;
  return edited ? `${MARK.warning} ${base.slice(2).trim()} · Edited after processing — changes ignored; add a new row to correct.` : base;
}

async function processInbox({ db, wb, kind, conn, stats, issue, tz, hook, fullCheck }) {
  const K = KINDS[kind];
  let t = await wb.readTable(K.table);
  let rows = parseRows(t, kind);

  // ---- 1. claim complete, settled rows that have no Transaction ID ------
  const candidates = [];
  const occurrences = new Map();
  for (const r of rows) {
    if (r.id || r.empty) continue;
    const n = (occurrences.get(r.fingerprint) ?? 0) + 1;
    occurrences.set(r.fingerprint, n);
    r.settleKey = `${kind}:${r.missing.length ? "inc:" : ""}${r.fingerprint}#${n}`;
    candidates.push(r);
  }
  const ready = new Set(candidates.length
    ? must(await db.rpc("excel_settle", { p_keys: candidates.map((r) => r.settleKey), p_seconds: conn.settle_seconds ?? 8 }), "settle")
    : []);
  const incompleteReady = new Set(candidates.length && candidates.some((r) => r.missing.length)
    ? must(await db.rpc("excel_settle", { p_keys: candidates.filter((r) => r.missing.length).map((r) => r.settleKey), p_seconds: INCOMPLETE_AFTER_S }), "settle")
    : []);

  await hook(`before-claim:${kind}`);
  const claims = [];
  for (const r of candidates) {
    if (r.missing.length) {
      if (incompleteReady.has(r.settleKey)) {
        const text = `${MARK.incomplete} Incomplete — fill in: ${r.missing.join(", ")}`;
        if (r.status !== text) await writeCells(wb, t.sheet, t.startCol, r.rowNumber, new Map([[r.cols.status, text]]));
      }
      continue;
    }
    if (!ready.has(r.settleKey)) continue;
    const id = crypto.randomUUID();
    await writeCells(wb, t.sheet, t.startCol, r.rowNumber, new Map([[r.cols.id, id], [r.cols.status, `${MARK.processing} Processing…`]]));
    claims.push({ ...r, newId: id });
    stats.claimed++;
  }
  await hook(`claimed:${kind}`);

  // ---- 2. verify claims (rows may have moved while we wrote) -------------
  if (claims.length) {
    const before = rows;
    t = await wb.readTable(K.table);
    rows = parseRows(t, kind);
    const byRow = new Map(rows.map((r) => [r.rowNumber, r]));
    const presentIds = new Set(rows.map((r) => r.id).filter(Boolean));
    for (const c of claims) {
      const now = byRow.get(c.rowNumber);
      if (now && now.id === c.newId && now.fingerprint === c.fingerprint) { c.verified = true; continue; }
      if (now && now.id === c.newId) {
        // Our ID landed on a different row (rows were inserted/deleted meanwhile): undo precisely.
        const lost = before.find((b) => b.id && !presentIds.has(b.id) && b.fingerprint === now.fingerprint);
        await writeCells(wb, t.sheet, t.startCol, c.rowNumber, new Map([[c.cols.id, lost?.id ?? ""], [c.cols.status, lost?.status ?? ""]]));
        now.id = lost?.id ?? ""; now.status = lost?.status ?? "";
      }
    }
    for (const c of claims.filter((x) => x.verified)) {
      must(await db.rpc("excel_register", { p_id: c.newId, p_kind: kind, p_raw: c.raw, p_fingerprint: c.fingerprint }), "register");
    }
  }
  await hook(`registered:${kind}`);

  // ---- 3. rows with an ID: apply pending, compute expected status --------
  const withId = rows.filter((r) => r.id);
  const seen = new Map();
  const dupRows = new Set();
  for (const r of withId) {
    if (!UUID.test(r.id)) continue;
    if (seen.has(r.id)) dupRows.add(r); else seen.set(r.id, r);
  }
  const awaiting = must(await db.from("excel_transactions").select("id").eq("kind", kind).is("written_back_at", null), "awaiting");
  const mustCheck = new Set(awaiting.map((a) => a.id));
  const idsToLoad = [...seen.keys()].filter((id) => {
    const r = seen.get(id);
    return fullCheck || mustCheck.has(id) || !(r.status.startsWith(MARK.applied) || r.status.startsWith(MARK.rejected) || r.status.startsWith(MARK.warning));
  });
  const records = new Map();
  for (const part of chunk(idsToLoad, 150)) {
    for (const rec of must(await db.from("excel_transactions").select("*").in("id", part), "load records")) records.set(rec.id, rec);
  }

  for (const id of idsToLoad) {
    const r = seen.get(id);
    let rec = records.get(id);
    if (!rec) {
      // Claimed in an earlier cycle that crashed before registering.
      rec = must(await db.rpc("excel_register", { p_id: id, p_kind: kind, p_raw: r.raw, p_fingerprint: r.fingerprint }), "register");
    }
    if (rec.status === "pending") {
      rec = must(await db.rpc(K.apply, { p_id: id }), "apply");
      if (rec.status === "applied") { stats.applied++; if (kind === "product") stats.products_created++; }
      else if (rec.status === "rejected") stats.rejected++;
      await hook(`applied:${kind}`);
    }
    records.set(id, rec);
  }

  // ---- 4. write statuses back --------------------------------------------
  const written = [];
  for (const [id, r] of seen) {
    const rec = records.get(id);
    if (!rec) continue;
    const edited = rec.fingerprint !== r.fingerprint && rec.status !== "pending";
    if (edited && !(rec.writeback_text ?? "").startsWith(MARK.warning)) {
      issue("edited_after_processing", `Row ${r.rowNumber} of “${K.table}” was edited after it had been processed; the edit was ignored.`,
        { transaction_id: id, details: { original: rec.raw, now: r.raw } });
    }
    const text = statusFor(rec, edited);
    const cells = new Map();
    if (r.status !== text) cells.set(r.cols.status, text);
    const proc = rec.processed_at ? formatTime(rec.processed_at, tz) : "";
    if (proc && r.processedAt !== proc) cells.set(r.cols.processedAt, proc);
    if (r.cols.date !== null && r.date === "" && rec.status === "applied" && proc) cells.set(r.cols.date, proc.slice(0, 16));
    if (cells.size) {
      await writeCells(wb, t.sheet, t.startCol, r.rowNumber, cells);
      stats.status_written++;
    }
    if (!rec.written_back_at || rec.writeback_text !== text) written.push({ id, text });
  }
  for (const r of dupRows) {
    const text = `${MARK.rejected} Duplicate Transaction ID (copied row?) — clear the ID cell to submit this row as a new transaction.`;
    if (r.status !== text) {
      await writeCells(wb, t.sheet, t.startCol, r.rowNumber, new Map([[r.cols.status, text]]));
      issue("duplicate_id", `Row ${r.rowNumber} of “${K.table}” repeats Transaction ID ${r.id}. It was not applied again.`, { severity: "info" });
    }
  }
  for (const r of withId.filter((x) => !UUID.test(x.id))) {
    const text = `${MARK.rejected} Invalid Transaction ID — clear it to submit this row.`;
    if (r.status !== text) await writeCells(wb, t.sheet, t.startCol, r.rowNumber, new Map([[r.cols.status, text]]));
  }
  if (written.length) must(await db.rpc("excel_mark_written", { p_items: written }), "mark written");
  await hook(`written:${kind}`);
}

// ----------------------------------------------------------- inventory ----
/** "Ahmed · −2 pcs · Main Warehouse · 2026-12-04 18:52" (time in the workbook's zone). */
export function activityText(a, sign, unit, tz) {
  if (!a) return "";
  return `${a.by || "Unknown"} · ${sign}${a.qty} ${unit} · ${a.store || "Unassigned"} · ${formatTime(a.at, tz).slice(0, 16)}`;
}

function desiredRow(p, tz) {
  const r = p.row;
  return {
    [INV.name]: r.name, [INV.barcode]: r.barcode, [INV.partNumber]: r.part_number, [INV.category]: r.category,
    [INV.location]: r.location, [INV.quantity]: r.quantity, [INV.minimum]: r.minimum_stock, [INV.critical]: r.critical_stock,
    [INV.unit]: r.unit, [INV.supplier]: r.supplier, [INV.updated]: formatTime(r.updated_at, tz).slice(0, 16), [INV.id]: p.product_id,
    [INV.lastAdded]: activityText(r.last_added, "+", r.unit, tz), [INV.lastRemoved]: activityText(r.last_removed, "−", r.unit, tz),
  };
}
const NUMERIC = new Set([INV.quantity, INV.minimum, INV.critical]);
const same = (name, a, b) => (NUMERIC.has(name) ? Number(cellText(a)) === Number(cellText(b)) && cellText(a) !== "" : cellText(a) === cellText(b));

async function reconcileInventory({ db, wb, conn, stats, issue, tz, hook }) {
  const t = await wb.readTable(TABLES.inventory);
  const h = headerMap(t.values, TABLES.inventory);
  // Columns added in later versions are optional, so older workbooks keep syncing.
  const names = Object.values(INV).filter((n) => !INV_OPTIONAL.includes(n) || h.map.has(n));
  names.forEach((n) => h.col(n));
  const width = t.values[0].length;
  const cId = h.col(INV.id);
  let snapshot = must(await db.rpc("excel_inventory_snapshot", {}), "snapshot");
  const byId = new Map(snapshot.map((p) => [p.product_id, p]));

  const rows = t.values.slice(1).map((v, i) => ({ v, rowNumber: t.startRow + 1 + i, id: cellText(v[cId]) }));
  const keep = new Map();
  const toDelete = [];
  const blanks = [];
  for (const r of rows) {
    const userCells = names.filter((n) => n !== INV.status).map((n) => cellText(r.v[h.col(n)]));
    if (!r.id) {
      if (userCells.every((x) => x === "")) { blanks.push(r); continue; }
      toDelete.push(r);
      issue("inventory_row_added", `A row was typed into the Inventory sheet (“${userCells[0] || userCells.find(Boolean)}”). Inventory is managed by the app; use the New Products sheet. The row was removed.`,
        { details: Object.fromEntries(names.map((n) => [n, r.v[h.col(n)]])) });
      continue;
    }
    if (!byId.has(r.id) || keep.has(r.id)) { toDelete.push(r); continue; }
    keep.set(r.id, r);
  }

  // ---- user edits (relative to what we last pushed) ----------------------
  const refetch = [];
  for (const [id, r] of keep) {
    const p = byId.get(id);
    const pushed = p.pushed;
    if (!pushed) continue;
    const sheet = (n) => r.v[h.col(n)];
    const minEdited = !same(INV.minimum, sheet(INV.minimum), pushed[INV.minimum]);
    const critEdited = !same(INV.critical, sheet(INV.critical), pushed[INV.critical]);
    if (minEdited || critEdited) {
      const min = Number(cellText(sheet(INV.minimum))), crit = Number(cellText(sheet(INV.critical)));
      if (!conn.allow_threshold_edits) {
        issue("threshold_edit_blocked", `Threshold edit for “${p.row.name}” ignored: editing thresholds in Excel is disabled.`, { product_id: id });
      } else if (!Number.isInteger(min) || !Number.isInteger(crit) || cellText(sheet(INV.minimum)) === "" || cellText(sheet(INV.critical)) === "") {
        issue("invalid_threshold", `Invalid threshold for “${p.row.name}” in Excel (minimum “${cellText(sheet(INV.minimum))}”, critical “${cellText(sheet(INV.critical))}”). Reverted.`, { product_id: id });
      } else {
        const res = must(await db.rpc("excel_apply_thresholds", { p_product_id: id, p_minimum: min, p_critical: crit, p_pushed_version: p.pushed_version }), "thresholds");
        if (res === "applied") { stats.thresholds_applied++; refetch.push(id); }
        else if (res === "conflict") issue("conflict", `“${p.row.name}”: thresholds were changed in the app and in Excel at the same time. The app's values were kept.`, { product_id: id, details: { excel: { minimum: min, critical: crit } } });
        else issue("invalid_threshold", `“${p.row.name}”: ${String(res).replace(/^invalid:/, "")} Reverted.`, { product_id: id });
      }
    }
    if (!same(INV.quantity, sheet(INV.quantity), pushed[INV.quantity])) {
      issue("quantity_edited", `Current Quantity of “${p.row.name}” was typed directly in Excel (${cellText(sheet(INV.quantity)) || "empty"}); it was restored to ${p.row.quantity}. Use the Stock Transactions sheet to change stock.`,
        { product_id: id, severity: "warning", details: { typed: sheet(INV.quantity), actual: p.row.quantity } });
      stats.reverted++;
    }
    for (const n of [INV.name, INV.barcode, INV.partNumber, INV.category, INV.location, INV.unit, INV.supplier, ...INV_OPTIONAL]) {
      if (!names.includes(n) || !(n in pushed)) continue;
      if (!same(n, sheet(n), pushed[n])) {
        issue("readonly_edited", `“${n}” of “${p.row.name}” was edited in Excel; it is managed in the app and was restored.`, { product_id: id, details: { column: n, typed: sheet(n) } });
        stats.reverted++;
      }
    }
  }
  if (refetch.length) {
    const fresh = must(await db.rpc("excel_inventory_snapshot", { p_ids: refetch }), "snapshot");
    for (const p of fresh) byId.set(p.product_id, p);
    snapshot = [...byId.values()];
  }
  await hook("inventory:edits");

  // ---- writes ------------------------------------------------------------
  const pushedItems = [];
  const toRowArray = (p, existing) => {
    const want = desiredRow(p, tz);
    const arr = existing ? [...existing] : Array(width).fill("");
    for (const n of names) {
      const c = h.col(n);
      arr[c] = n === INV.status ? STATUS_FORMULA : typeof want[n] === "string" ? safeText(want[n]) : want[n];
    }
    return { arr, want };
  };
  const lastCol = colLetter(t.startCol + width - 1), firstCol = colLetter(t.startCol);
  let wrote = false;

  for (const p of snapshot) {
    const r = keep.get(p.product_id);
    if (!r) continue;
    const want = desiredRow(p, tz);
    // Only the cells that differ are written (minimises clobbering concurrent edits).
    const cells = new Map();
    for (const n of names) {
      if (n !== INV.status && !same(n, r.v[h.col(n)], want[n])) cells.set(h.col(n), typeof want[n] === "string" ? safeText(want[n]) : want[n]);
    }
    const differs = cells.size > 0;
    if (differs) {
      await writeCells(wb, t.sheet, t.startCol, r.rowNumber, cells);
      stats.pushed++; wrote = true;
    }
    if (differs || p.version > p.pushed_version || !p.pushed) pushedItems.push({ product_id: p.product_id, version: p.version, pushed: want });
  }

  const missing = snapshot.filter((p) => !keep.has(p.product_id));
  // Reuse blank rows first (a table always keeps at least one row).
  for (const r of blanks) {
    const p = missing.shift();
    if (!p) break;
    const { arr, want } = toRowArray(p, null);
    await wb.writeRange(t.sheet, `${firstCol}${r.rowNumber}:${lastCol}${r.rowNumber}`, { formulas: [arr] });
    pushedItems.push({ product_id: p.product_id, version: p.version, pushed: want });
    stats.added_rows++; wrote = true;
  }
  for (const part of chunk(missing, 200)) {
    const values = part.map((p) => toRowArray(p, null).arr);
    await wb.addRows(TABLES.inventory, values);
    part.forEach((p) => pushedItems.push({ product_id: p.product_id, version: p.version, pushed: desiredRow(p, tz) }));
    stats.added_rows += part.length; wrote = true;
  }
  // Delete from the bottom so row numbers stay valid; never delete the last remaining row.
  const remaining = rows.length + stats.added_rows;
  let deletable = toDelete.sort((a, b) => b.rowNumber - a.rowNumber);
  if (remaining - deletable.length < 1) {
    const [keepOne, ...rest] = deletable;
    await wb.clearRange(t.sheet, `${firstCol}${keepOne.rowNumber}:${lastCol}${keepOne.rowNumber}`);
    deletable = rest;
  }
  for (const r of deletable) {
    await wb.deleteRange(t.sheet, `${firstCol}${r.rowNumber}:${lastCol}${r.rowNumber}`);
    stats.removed_rows++; wrote = true;
  }
  if (pushedItems.length) must(await db.rpc("excel_mark_pushed", { p_items: pushedItems }), "mark pushed");
  if (wrote) {
    await wb.writeRange(SHEETS.dashboard, "C15", { values: [[formatTime(new Date(), tz) + (tz === "UTC" ? " UTC" : "")]] }).catch(() => {});
  }
  await hook("inventory:written");
}

// ------------------------------------------------- report table writing ---
/**
 * Makes data rows [from, …) of a table equal to `rows` (arrays in header
 * order): overwrites existing rows in place, deletes surplus rows (a table
 * always keeps one row, which is then cleared) and appends the rest.
 * Every write sets absolute values, so retrying after a failure is safe.
 */
async function writeTail(wb, table, t, n, from, rows) {
  const first = colLetter(t.startCol), last = colLetter(t.startCol + t.width - 1);
  const rowAt = (i) => t.startRow + 1 + i; // sheet row of data index i
  const overwrite = Math.max(0, Math.min(n - from, rows.length));
  for (let i = 0; i < overwrite; i += WRITE_CHUNK) {
    const part = rows.slice(i, Math.min(i + WRITE_CHUNK, overwrite));
    await wb.writeRange(t.sheet, `${first}${rowAt(from + i)}:${last}${rowAt(from + i + part.length - 1)}`, { values: part });
  }
  const surplusFrom = from + rows.length;
  if (surplusFrom < n) {
    let start = surplusFrom;
    if (start === 0) { // keep one (blank) row: Excel tables cannot be empty
      await wb.clearRange(t.sheet, `${first}${rowAt(0)}:${last}${rowAt(0)}`);
      start = 1;
    }
    if (start < n) await wb.deleteRange(t.sheet, `${first}${rowAt(start)}:${last}${rowAt(n - 1)}`);
  }
  for (let i = overwrite; i < rows.length; i += WRITE_CHUNK) {
    await wb.addRows(table, rows.slice(i, i + WRITE_CHUNK));
  }
}

/** Maps objects keyed by header name to arrays in the sheet's column order. */
function toArrays(t, columns, objs, table) {
  const idx = columns.map((name) => {
    const i = t.headers.indexOf(name);
    if (i < 0) throw Object.assign(new Error(`Column "${name}" is missing from table ${table}. Do not rename or delete header cells (or recreate the workbook).`), { layout: true });
    return i;
  });
  return objs.map((o) => {
    const arr = Array(t.width).fill("");
    columns.forEach((name, k) => { const v = o[name]; arr[idx[k]] = typeof v === "string" ? safeText(v) : v ?? ""; });
    return arr;
  });
}

const sameRows = (a, b) => a.length === b.length && a.every((row, i) => row.every((v, j) => {
  const w = b[i][j];
  return typeof v === "number" || typeof w === "number" ? Number(cellText(v)) === Number(cellText(w)) && cellText(w) !== "" : cellText(v).replace(/^'/, "") === cellText(w);
}));

// -------------------------------------------------------------- reports ---
function reportRows(rep, tz) {
  const time = (v) => (v ? formatTime(v, tz).slice(0, 16) : "");
  return {
    storeSummary: { table: TABLES.storeSummary, columns: Object.values(SUM), objs: rep.store_summary.map((r) => ({
      [SUM.store]: r.store, [SUM.items]: Number(r.items), [SUM.quantity]: Number(r.quantity), [SUM.lastMovement]: time(r.last_movement) })) },
    storeStock: { table: TABLES.storeStock, columns: Object.values(SBS), objs: rep.store_stock.map((r) => ({
      [SBS.store]: r.store, [SBS.name]: r.name, [SBS.barcode]: r.barcode, [SBS.partNumber]: r.part_number, [SBS.category]: r.category,
      [SBS.quantity]: r.quantity, [SBS.unit]: r.unit, [SBS.total]: r.total, [SBS.status]: statusText(r.total, r.minimum, r.critical) })) },
    lowStock: { table: TABLES.lowStock, columns: Object.values(LOW), objs: rep.low_stock.map((r) => ({
      [LOW.status]: statusText(r.quantity, r.minimum, r.critical), [LOW.name]: r.name, [LOW.barcode]: r.barcode, [LOW.partNumber]: r.part_number,
      [LOW.quantity]: r.quantity, [LOW.minimum]: r.minimum, [LOW.critical]: r.critical, [LOW.unit]: r.unit,
      [LOW.stores]: r.stores || "None in any store", [LOW.lastRemoved]: activityText(r.last_removed, "−", r.unit, tz) })) },
  };
}

async function syncReports({ db, wb, stats, tz, fullCheck, hashes, hook }) {
  const rep = must(await db.rpc("excel_reports"), "reports");
  for (const [key, def] of Object.entries(reportRows(rep, tz))) {
    const hash = fp(def.objs);
    if (!fullCheck && hashes[key] === hash) continue;
    const cur = await wb.readTable(def.table);
    const t = { sheet: cur.sheet, startRow: cur.startRow, startCol: cur.startCol, width: cur.values[0].length,
      headers: cur.values[0].map((h) => cellText(h)) };
    const want = toArrays(t, def.columns, def.objs, def.table);
    const have = cur.values.slice(1).filter((r, i, all) => !(all.length === 1 && r.every((v) => cellText(v) === "")));
    if (!sameRows(want, have)) {
      await writeTail(wb, def.table, t, cur.values.length - 1, 0, want);
      stats.reports_written++;
    }
    hashes[key] = hash;
    must(await db.from("excel_connection").update({ report_hashes: hashes }).eq("id", 1), "report hash");
    await hook(`report:${key}`);
  }
}

// ---------------------------------------------------- transaction history --
function historyObj(m, tz) {
  const t = (v) => (v ? formatTime(v, tz).slice(0, 16) : "");
  return {
    [HIST.id]: Number(m.id), [HIST.at]: t(m.at), [HIST.type]: String(m.type).toUpperCase(), [HIST.name]: m.name,
    [HIST.barcode]: m.barcode, [HIST.partNumber]: m.part_number, [HIST.quantity]: m.quantity, [HIST.change]: m.delta,
    [HIST.before]: m.before, [HIST.after]: m.after, [HIST.unit]: m.unit,
    [HIST.fromStore]: m.from_store, [HIST.fromLocation]: m.from_location, [HIST.toStore]: m.to_store, [HIST.toLocation]: m.to_location,
    [HIST.user]: m.user, [HIST.reference]: m.reference, [HIST.notes]: m.notes, [HIST.source]: m.source,
    [HIST.offline]: t(m.client_at), [HIST.undoOf]: m.reverses ? Number(m.reverses) : "",
  };
}

async function loadHistory(db, after) {
  const out = [];
  for (;;) {
    const page = must(await db.rpc("excel_history", { p_after: after, p_limit: HISTORY_PAGE }), "history");
    out.push(...page);
    if (page.length < HISTORY_PAGE) return out;
    after = Number(page.at(-1).id);
  }
}

async function syncHistory({ db, wb, conn, stats, tz, fullCheck, hook, log }) {
  const t = await wb.readHeader(TABLES.history);
  const columns = Object.values(HIST);
  toArrays(t, columns, [], TABLES.history); // layout check
  const idCol = await wb.readColumn(TABLES.history, HIST.id);
  const cells = idCol.slice(1);
  const n = cells.length;
  // A brand-new table has one blank row.
  const sheetIds = n === 1 && cellText(cells[0]) === "" ? [] : cells.map((v) => Number(cellText(v)) || 0);
  const cursor = Number(conn.history_cursor);
  const work = must(await db.rpc("excel_pending_work"), "pending work");

  // Fast path: the sheet ends exactly where we stopped last time → append only.
  const consistent = sheetIds.length === Number(conn.history_rows) && Number(work.history_count_upto) === sheetIds.length
    && (sheetIds.length === 0 ? cursor === 0 || Number(work.history_count_upto) === 0 : sheetIds.at(-1) === cursor);
  let from, rows, last;
  if (consistent && !fullCheck) {
    const fresh = await loadHistory(db, cursor);
    if (!fresh.length) return;
    from = sheetIds.length; rows = fresh;
  } else {
    // Compare every Movement ID with the database and rewrite from the first difference.
    const upto = Number(work.max_movement_id);
    const dbIds = must(await db.rpc("excel_history_ids", { p_upto: upto }), "history ids").map(Number);
    let k = 0;
    while (k < dbIds.length && k < sheetIds.length && dbIds[k] === sheetIds[k]) k++;
    if (k === dbIds.length && k === sheetIds.length) {
      if (cursor !== upto || Number(conn.history_rows) !== k) {
        must(await db.from("excel_connection").update({ history_cursor: upto, history_rows: k }).eq("id", 1), "history cursor");
      }
      return;
    }
    if (k < sheetIds.length) {
      stats.history_repaired += sheetIds.length - k;
      log(`history: sheet differs from the database at row ${k + 1}; rewriting ${sheetIds.length - k} row(s)`);
    }
    from = k;
    rows = k < dbIds.length ? await loadHistory(db, k === 0 ? 0 : dbIds[k - 1]) : [];
  }
  await hook("history:before-write");
  await writeTail(wb, TABLES.history, t, sheetIds.length === 0 ? n : sheetIds.length, from, toArrays(t, columns, rows.map((m) => historyObj(m, tz)), TABLES.history));
  last = rows.length ? Number(rows.at(-1).id) : (from > 0 ? sheetIds[from - 1] : 0);
  stats.history_appended += rows.length;
  must(await db.from("excel_connection").update({ history_cursor: last, history_rows: from + rows.length }).eq("id", 1), "history cursor");
  await hook("history:written");
}

// --------------------------------------------------------------- lists ----
async function syncLists({ db, wb, conn }) {
  const lists = must(await db.rpc("excel_lists"), "lists");
  const hash = fp(lists);
  if (hash === conn.lists_hash) return;
  const cols = [lists.locations, lists.categories, lists.units, ["ADD", "REMOVE"], lists.suppliers, lists.users]
    .map((a) => (a ?? []).slice(0, LIST_ROWS).map(safeText));
  const n = Math.max(1, ...cols.map((c) => c.length));
  await wb.clearRange(SHEETS.lists, `A2:F${LIST_ROWS + 1}`);
  const values = Array.from({ length: n }, (_, i) => cols.map((c) => c[i] ?? ""));
  await wb.writeRange(SHEETS.lists, `A2:F${n + 1}`, { values });
  must(await db.from("excel_connection").update({ lists_hash: hash }).eq("id", 1), "lists hash");
}
