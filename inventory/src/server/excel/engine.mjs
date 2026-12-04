// Two-way sync between the database (source of truth) and the Excel workbook.
//
// One cycle (guarded by a database lease so only one runs at a time):
//   1. Stock Transactions: claim new rows by writing a Transaction ID, verify
//      the claim, register + apply them exactly once (the ID is the movement's
//      idempotency key), write ✅/❌ results back.
//   2. New Products: same flow, creating products.
//   3. Inventory: apply threshold edits made in Excel (app wins conflicts),
//      revert forbidden edits (quantities etc.), push app changes, add/remove
//      rows. Loop-safe: only values that differ from the last push count as
//      user edits, and only cells that differ from the database are written.
//   4. Lists: refresh dropdown values when they change.
// Failures leave the database inbox intact; the next cycle resumes from it.
import crypto from "node:crypto";
import { Workbook, GraphError, colLetter } from "./graph.mjs";
import {
  SHEETS, TABLES, INV, TX, NP, STATUS_FORMULA, MARK, LIST_ROWS,
} from "./layout.mjs";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const INCOMPLETE_AFTER_S = 90;
const FULL_CHECK_EVERY_MS = 5 * 60 * 1000;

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
/** Text that Excel would interpret as a formula is written as literal text. */
const safeText = (s) => (typeof s === "string" && /^[=+\-@]/.test(s) ? `'${s}` : s);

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
  const tz = ctx.timeZone ?? process.env.EXCEL_TIMEZONE ?? "UTC";
  const hook = ctx.hook ?? (() => {});

  const conn = must(await db.from("excel_connection").select("*").eq("id", 1).single(), "load connection");
  if (!conn.enabled || !conn.item_id || !conn.drive_id) return { skipped: "not_configured" };
  if (!ctx.force && conn.next_attempt_at && new Date(conn.next_attempt_at) > new Date()) {
    return { skipped: "backoff", next_attempt_at: conn.next_attempt_at };
  }
  const leased = must(await db.rpc("excel_lease_acquire", { p_owner: owner, p_seconds: 180 }), "lease");
  if (!leased) return { skipped: "busy" };

  const run = must(await db.from("excel_sync_runs").insert({ trigger }).select().single(), "start run");
  const stats = { applied: 0, rejected: 0, claimed: 0, products_created: 0, pushed: 0, added_rows: 0, removed_rows: 0,
    thresholds_applied: 0, reverted: 0, status_written: 0, issues: 0, graph_requests: 0 };
  const started = Date.now();
  const startRequests = graph.requests;
  const wb = new Workbook(graph, { driveId: conn.drive_id, itemId: conn.item_id });
  const issues = [];
  const issue = (kind, message, extra = {}) => issues.push({ kind, message, severity: extra.severity ?? "warning",
    product_id: extra.product_id ?? null, transaction_id: extra.transaction_id ?? null, details: extra.details ?? null });

  try {
    await wb.openSession();
    await hook("session");
    const fullCheck = trigger === "manual" || !conn.last_success_at ||
      Date.now() - new Date(conn.last_full_check_at ?? 0).getTime() > FULL_CHECK_EVERY_MS;

    for (const kind of ["stock", "product"]) {
      try {
        await processInbox({ db, wb, kind, conn, stats, issue, tz, hook, fullCheck, log });
      } catch (e) {
        if (!e.layout) throw e;
        issue("layout", e.message, { severity: "error" });
      }
    }
    try {
      await reconcileInventory({ db, wb, conn, stats, issue, tz, hook, log });
    } catch (e) {
      if (!e.layout) throw e;
      issue("layout", e.message, { severity: "error" });
    }
    await syncLists({ db, wb, conn });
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
function desiredRow(p, tz) {
  const r = p.row;
  return {
    [INV.name]: r.name, [INV.barcode]: r.barcode, [INV.partNumber]: r.part_number, [INV.category]: r.category,
    [INV.location]: r.location, [INV.quantity]: r.quantity, [INV.minimum]: r.minimum_stock, [INV.critical]: r.critical_stock,
    [INV.unit]: r.unit, [INV.supplier]: r.supplier, [INV.updated]: formatTime(r.updated_at, tz).slice(0, 16), [INV.id]: p.product_id,
  };
}
const NUMERIC = new Set([INV.quantity, INV.minimum, INV.critical]);
const same = (name, a, b) => (NUMERIC.has(name) ? Number(cellText(a)) === Number(cellText(b)) && cellText(a) !== "" : cellText(a) === cellText(b));

async function reconcileInventory({ db, wb, conn, stats, issue, tz, hook }) {
  const t = await wb.readTable(TABLES.inventory);
  const h = headerMap(t.values, TABLES.inventory);
  const names = Object.values(INV);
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
    for (const n of [INV.name, INV.barcode, INV.partNumber, INV.category, INV.location, INV.unit, INV.supplier]) {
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
