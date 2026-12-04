// LIVE verification against a REAL Microsoft 365 SharePoint / OneDrive workbook.
// Run through scripts/excel-verify-live.mjs (sets up a throw-away PostgreSQL +
// API stub; your production database is never touched).
//
// Uses the real sync engine, the real token flow and the real Microsoft Graph
// API — no mocks. Credentials come ONLY from environment variables on the
// machine running it (never from the repository or chat):
//   MS_AUTH_MODE=app  MS_TENANT_ID  MS_CLIENT_ID  MS_CLIENT_SECRET
//   MS_SHAREPOINT_SITE=https://<tenant>.sharepoint.com/sites/<site>   (or MS_DRIVE_ID)
//   MS_SHAREPOINT_LIBRARY (optional, default library "Documents")
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { GraphClient, Workbook } from "../../src/server/excel/graph.mjs";
import { createTokenProvider, authMode } from "../../src/server/excel/auth.mjs";
import { runSyncCycle, formatTime } from "../../src/server/excel/engine.mjs";
import { createWorkbook, resolveSharePointDrive } from "../../src/server/excel/setup.mjs";
import { STATUS_TEXT, TABLES, INV, HIST } from "../../src/server/excel/layout.mjs";

const API = process.env.SUPABASE_TEST_URL;
const ADMIN = "00000000-0000-0000-0000-00000000000a";
const AHMED = "00000000-0000-0000-0000-00000000000c";
const TZ = "Asia/Muscat";
let failures = 0, passes = 0;
const ok = (cond, label, extra) => {
  if (cond) { passes++; console.log(`PASS: ${label}`); }
  else { failures++; console.log(`FAIL: ${label}${extra !== undefined ? ` — ${JSON.stringify(extra).slice(0, 600)}` : ""}`); }
};
const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 10 });
const q = async (sql, p) => (await pool.query(sql, p)).rows;
const one = async (sql, p) => (await q(sql, p))[0];
async function asUser(id, sql, params) {
  const c = await pool.connect();
  try {
    await c.query("begin");
    await c.query("select set_config('request.jwt.claim.sub', $1, true)", [id]);
    await c.query("set local role authenticated");
    const r = await c.query(sql, params);
    await c.query("commit");
    return r.rows;
  } catch (e) { await c.query("rollback"); throw e; } finally { c.release(); }
}
const db = createClient(API, "service-role-test-key", { auth: { persistSession: false, autoRefreshToken: false } });
const ahmed = createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer tok-${AHMED}` } } });

const mode = authMode();
const dry = !!process.env.MS_GRAPH_BASE_URL; // dry run of this script against the test mock
if (mode === "delegated") {
  console.log("FAIL: set MS_AUTH_MODE=app with MS_TENANT_ID, MS_CLIENT_ID, MS_CLIENT_SECRET and MS_SHAREPOINT_SITE (see README → Excel).");
  process.exit(2);
}
const graph = new GraphClient({ baseUrl: process.env.MS_GRAPH_BASE_URL, getToken: createTokenProvider(), log: (m) => console.log(`  [graph] ${m}`) });
const sync = async (extra = {}) => {
  const t = Date.now();
  const r = await runSyncCycle({ db, graph, trigger: "live-test", force: true, log: (m) => console.log(`  [sync] ${m}`), ...extra });
  console.log(`  cycle: ${Date.now() - t} ms, ${r.stats?.graph_requests ?? "?"} Graph requests${r.idle ? " (idle)" : ""}${r.ok ? "" : `, error: ${r.error}`}`);
  return r;
};

let wb;
async function table(name) {
  const t = await wb.readTable(name);
  const [header, ...rows] = t.values;
  return { ...t, header, rows: rows.map((r, i) => ({ obj: Object.fromEntries(header.map((h, j) => [h, r[j]])), row: t.startRow + 1 + i })) };
}
const objs = async (name) => (await table(name)).rows.map((r) => r.obj).filter((o) => Object.values(o).some((v) => v !== ""));
async function editCell(name, match, column, value) {
  const t = await table(name);
  const r = t.rows.find((x) => Object.entries(match).every(([k, v]) => String(x.obj[k]) === String(v)));
  if (!r) throw new Error(`row not found in ${name}`);
  let L = "", n = t.startCol + t.header.indexOf(column) + 1;
  while (n > 0) { const m = (n - 1) % 26; L = String.fromCharCode(65 + m) + L; n = Math.floor((n - 1) / 26); }
  await wb.writeRange(t.sheet, `${L}${r.row}`, { values: [[value]] });
}
const inv = async (n) => (await objs(TABLES.inventory)).find((o) => o[INV.name] === n);
const histIds = async () => (await objs(TABLES.history)).map((o) => Number(o[HIST.id]));
const dbIds = async () => (await q("select id from stock_movements order by id")).map((r) => Number(r.id));
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const stockOf = async (id) => (await one("select current_stock from products where id = $1", [id])).current_stock;

try {
  // 0. Microsoft sign-in with the Entra app (client credentials) and drive lookup.
  let driveId = process.env.MS_DRIVE_ID || null;
  try {
    await graph.getToken();
    console.log(`Microsoft token obtained (mode: ${mode})`);
    if (!driveId && process.env.MS_SHAREPOINT_SITE) {
      const d = await resolveSharePointDrive(graph, process.env.MS_SHAREPOINT_SITE, process.env.MS_SHAREPOINT_LIBRARY);
      driveId = d.driveId;
      ok(true, `SharePoint site "${d.siteName}" resolved, library "${d.library}"`);
    }
  } catch (e) {
    console.log(`FAIL: Microsoft sign-in / SharePoint lookup failed — ${e.status ?? ""} ${e.message}`);
    console.log("Check: app registration permissions (Sites.Selected granted on the site, admin consent), tenant id, client id, secret expiry.");
    process.exit(2);
  }
  if (!driveId && mode === "app") { console.log("FAIL: set MS_SHAREPOINT_SITE or MS_DRIVE_ID"); process.exit(2); }

  // 1. Create the report workbook from our template.
  const stamp = new Date().toISOString().replace(/[:T]/g, "-").slice(0, 16);
  const item = await createWorkbook({ db, graph, driveId, path: `Inventory Report Tests/Inventory report live test ${stamp}.xlsx`,
    companyName: "Live test", authMode: mode, account: mode === "app" ? `app:${process.env.MS_CLIENT_ID}` : null, siteUrl: process.env.MS_SHAREPOINT_SITE ?? null });
  ok(item?.id, `workbook uploaded: ${item.webUrl}`);
  const conn = await one("select drive_id, item_id from excel_connection");
  wb = new Workbook(graph, { driveId: conn.drive_id, itemId: conn.item_id });

  // 2. Excel recognizes the generated tables (and no input sheets exist).
  const names = dry ? ["Inventory", "StoreSummary", "StockByStore", "LowStock", "TransactionHistory"] : (await graph.get(`${wb.base}/tables?$select=name`)).value.map((t) => t.name);
  ok([TABLES.inventory, TABLES.storeSummary, TABLES.storeStock, TABLES.lowStock, TABLES.history].every((n) => names.includes(n)) && !names.includes(TABLES.transactions),
    "Excel sees Inventory, StoreSummary, StockByStore, LowStock, TransactionHistory (no input tables)", names);

  // 3. First sync: everything from the database.
  let r = await sync();
  ok(r.ok, "first sync cycle succeeds against real Excel", r);
  const pid = (await one("select id from products where sku = 'CAB-001'")).id;
  const initial = await one("select created_at from stock_movements where product_id = $1 and type = 'initial'", [pid]);
  let row = await inv("Samsung Cable");
  ok(row && row[INV.quantity] === 24 && String(row[INV.barcode]) === "6291041500213", "Inventory row written (barcode kept as text)", row);
  ok(row?.[INV.status] === STATUS_TEXT.healthy, "Stock Status formula calculated by Excel (Healthy)", row?.[INV.status]);
  ok(row?.[INV.lastAdded] === `Nasr · +24 pcs · Main Warehouse · ${formatTime(initial.created_at, TZ).slice(0, 16)}`, "Last Added with Oman time reads back unchanged", row?.[INV.lastAdded]);
  ok(same(await histIds(), await dbIds()), "Transaction History = database");
  const h0 = (await objs(TABLES.history))[0];
  ok(h0[HIST.at] === formatTime(initial.created_at, TZ).slice(0, 16), "history time stays text in Oman time (not converted)", h0[HIST.at]);
  const kpi = dry ? { values: [[1]] } : await graph.get(`${wb.base}/worksheets('Dashboard')/range(address='A1:F25')?$select=values`);
  const flat = kpi.values.flat();
  ok(flat.some((v) => typeof v === "number") && !flat.some((v) => typeof v === "string" && v.startsWith("#")), "Dashboard formulas calculate without errors", kpi.values.filter((x) => x.some((v) => v !== "")));

  // 4. Idle cycle: no Microsoft call.
  r = await sync({ trigger: "poll" });
  ok(r.ok && r.idle, "idle cycle skips Microsoft Graph", r);

  // 5. App remove (technician) → history + last removed.
  const rm = await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 3 });
  ok(!rm.error, "technician removes 3 in the app", rm.error);
  r = await sync({ trigger: "poll" });
  ok(r.ok && r.stats.history_appended === 1 && same(await histIds(), await dbIds()), "exactly one history row appended", r.stats);
  row = await inv("Samsung Cable");
  ok(row[INV.quantity] === 21 && String(row[INV.lastRemoved]).startsWith("Ahmed · −3 pcs · Main Warehouse · "), "Inventory shows 21 and Last Removed by Ahmed", row);

  // 6. Stores, low stock, statuses.
  const storeB = (await asUser(ADMIN, "insert into locations (name, kind) values ('Store B', 'warehouse') returning id"))[0].id;
  await asUser(ADMIN, "select stock_transfer($1, (select location_id from stock_levels where product_id = $1 and quantity > 0 limit 1), $2, 5)", [pid, storeB]);
  await asUser(ADMIN, "update products set minimum_stock = 25, critical_stock = 10 where id = $1", [pid]);
  r = await sync({ trigger: "poll" });
  const sbs = await objs(TABLES.storeStock);
  ok(sbs.find((x) => x.Store === "Store B")?.["Quantity in Store"] === 5 && sbs.find((x) => x.Store === "Main Warehouse")?.["Quantity in Store"] === 16, "Stock by Store in Excel", sbs);
  const low = await objs(TABLES.lowStock);
  ok(low[0]?.["Stock Status"] === STATUS_TEXT.low && low[0]?.["Available In"] === "Main Warehouse: 16 · Store B: 5", "Low & Out of Stock in Excel", low);
  ok((await inv("Samsung Cable"))[INV.status] === STATUS_TEXT.low, "Excel's Stock Status formula agrees (Low)");
  ok((await objs(TABLES.storeSummary)).some((x) => x.Store === "Store B" && x["Total Quantity"] === 5), "Dashboard stock per store");

  // 7. Quantity typed in Excel is reverted; never becomes a movement.
  await editCell(TABLES.inventory, { [INV.name]: "Samsung Cable" }, INV.quantity, 999);
  r = await sync({ trigger: "webhook" });
  ok((await inv("Samsung Cable"))[INV.quantity] === 21 && await stockOf(pid) === 21, "typed quantity reverted, database unchanged", r.stats);

  // 8. Tampered history repaired, no duplicates.
  const t = await wb.readHeader(TABLES.history);
  const firstRow = (await wb.readTable(TABLES.history)).values[1];
  await wb.addRows(TABLES.history, [firstRow.map((v) => (typeof v === "string" && /^\d{4}-|^\d+$/.test(v) ? `'${v}` : v))]); // a copied row
  r = await sync({ trigger: "webhook" });
  ok(r.ok && same(await histIds(), await dbIds()), "duplicated history row in Excel detected and removed", { stats: r.stats, width: t.width });

  // 9. Volume: 600 movements appended in chunks.
  await asUser(ADMIN, "select stock_add($1, 1, null, null, gen_random_uuid()) from generate_series(1, 600)", [pid]);
  r = await sync({ trigger: "poll" });
  ok(r.ok && r.stats.history_appended === 600 && same(await histIds(), await dbIds()), "600 new movements appended, history = database", r.stats);

  // 10. Two workers at once: one holds the lease, no duplicates.
  await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 1 });
  const [a, b] = await Promise.all([sync({ owner: "w1", trigger: "poll" }), sync({ owner: "w2", trigger: "poll" })]);
  ok(same(await histIds(), await dbIds()), "two concurrent workers: no duplicate rows", { a: a.skipped ?? a.ok, b: b.skipped ?? b.ok });

  // 11. Failure + recovery: bad credentials while movements continue.
  const bad = new GraphClient({ baseUrl: process.env.MS_GRAPH_BASE_URL, getToken: async () => "invalid-token", maxRetries: 0 });
  for (let i = 0; i < 3; i++) await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 1 });
  const rb = await runSyncCycle({ db, graph: bad, trigger: "live-test", force: true });
  ok(rb.ok === false && /authoriz/i.test(rb.error ?? ""), "invalid token: cycle fails cleanly and is recorded", rb.error);
  r = await sync({ trigger: "poll" });
  ok(r.ok && r.stats.history_appended === 3 && same(await histIds(), await dbIds()), "missed movements recovered on the next healthy cycle", r.stats);
  ok((await inv("Samsung Cable"))[INV.quantity] === await stockOf(pid), "Excel quantity = database after recovery");

  console.log(`\nWorkbook kept for inspection: ${item.webUrl}`);
} catch (e) {
  failures++;
  console.log(`FAIL: exception ${e.status ?? ""} ${e.code ?? ""} ${e.message}`);
} finally {
  await pool.end();
}
console.log(`\n${passes} passed, ${failures} failed`);
console.log(failures ? "LIVE EXCEL VERIFICATION FAILED" : dry ? "DRY RUN PASSED (test mock — NOT a Microsoft 365 verification)" : "LIVE EXCEL VERIFICATION PASSED (real Microsoft 365 workbook)");
process.exit(failures ? 1 : 0);
