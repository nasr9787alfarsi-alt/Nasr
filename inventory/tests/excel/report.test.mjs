// P2 reporting workbook tests (run via tests/excel/run.sh).
// Database: REAL PostgreSQL with all migrations, through the Supabase stub.
// Microsoft Graph: the test MOCK in graph-mock.mjs — it proves the engine's
// logic, NOT compatibility with Microsoft 365 (see tests/excel/live.test.mjs).
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { startGraphMock } from "./graph-mock.mjs";
import { GraphClient } from "../../src/server/excel/graph.mjs";
import { runSyncCycle, formatTime } from "../../src/server/excel/engine.mjs";
import { createWorkbook, resolveSharePointDrive } from "../../src/server/excel/setup.mjs";
import { STATUS_TEXT, HIST, INV } from "../../src/server/excel/layout.mjs";

const API = process.env.SUPABASE_TEST_URL;
const ADMIN = "00000000-0000-0000-0000-00000000000a";
const AHMED = "00000000-0000-0000-0000-00000000000c";
const TZ = "Asia/Muscat";
let failures = 0, passes = 0;
const ok = (cond, label, extra) => {
  if (cond) { passes++; console.log(`PASS: ${label}`); }
  else { failures++; console.log(`FAIL: ${label}${extra !== undefined ? ` — ${JSON.stringify(extra).slice(0, 600)}` : ""}`); }
};

const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 20 });
const q = async (sql, params) => (await pool.query(sql, params)).rows;
const one = async (sql, params) => (await q(sql, params))[0];
/** Runs SQL as a signed-in app user (same checks as the app). */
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
const ahmedApi = createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer tok-${AHMED}` } } });

const { server, port } = await startGraphMock(0);
const MOCK = `http://127.0.0.1:${port}`;
const graph = new GraphClient({ baseUrl: MOCK, getToken: async () => "test-token", maxRetries: 1 });
const ctl = async (path, body = {}) => (await fetch(`${MOCK}/__mock/${path}`, { method: "POST", body: JSON.stringify(body) })).json();
const state = () => ctl("state");
const sync = (extra = {}) => runSyncCycle({ db, graph, trigger: "test", force: true, ...extra });
const table = async (name) => (await state()).tables[name];
const histRows = async () => (await table("TransactionHistory")).rows.filter((r) => r[HIST.id] !== "");
const dbIds = async () => (await q("select id from stock_movements order by id")).map((r) => Number(r.id));
const sameList = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const cable = "Samsung Cable";
const cableId = (await one("select id from products where sku = 'CAB-001'")).id;
const remove = (qty, extra = {}) => asUser(AHMED, "select stock_remove($1, $2, null, null, gen_random_uuid())", [cableId, qty]).then((r) => r, (e) => ({ error: e.message, ...extra }));

// ------------------------------------------------------------------ setup --
ok(!(await one("select inbox_enabled from excel_connection")).inbox_enabled, "Excel input is off by default");
const item = await createWorkbook({ db, graph, path: "Inventory/Report.xlsx", companyName: "Stores Co", authMode: "app" });
let st = await state();
const tables = Object.keys(st.tables).sort();
ok(sameList(tables, ["Inventory", "LowStock", "StockByStore", "StoreSummary", "TransactionHistory"]),
  "report workbook: Inventory, Store summary, Stock by Store, Low & Out, Transaction History — no input sheets", tables);

let r = await sync();
ok(r.ok, "first cycle succeeds", r);

// Inventory: last added / removed, Oman time
const initial = await one("select created_at from stock_movements where product_id = $1 and type = 'initial'", [cableId]);
let inv = (await table("Inventory")).rows.find((x) => x[INV.name] === cable);
const omanInitial = formatTime(initial.created_at, TZ).slice(0, 16);
ok(inv?.[INV.lastAdded] === `Nasr · +24 pcs · Main Warehouse · ${omanInitial}`, "Inventory: Last Added = who · qty · store · Oman time", inv?.[INV.lastAdded]);
ok(inv?.[INV.lastRemoved] === "", "Inventory: Last Removed empty before any removal");
ok(omanInitial === new Intl.DateTimeFormat("sv-SE", { timeZone: "Asia/Muscat", dateStyle: "short", timeStyle: "short" }).format(new Date(initial.created_at)),
  "times are Asia/Muscat (UTC+4)", omanInitial);

// History
let hist = await histRows();
ok(sameList(hist.map((h) => h[HIST.id]), await dbIds()), "Transaction History holds every movement, in order", hist.map((h) => h[HIST.id]));
ok(hist[0][HIST.at] === omanInitial && hist[0][HIST.type] === "INITIAL" && hist[0][HIST.user] === "Nasr" && hist[0][HIST.toStore] === "Main Warehouse",
  "history row: Oman time, type, user, store", hist[0]);
let sum = (await table("StoreSummary")).rows;
ok(sum.some((s) => s.Store === "Main Warehouse" && s["Total Quantity"] === 24 && s["Items in Stock"] === 1), "Dashboard: stock per store", sum);
let sbs = (await table("StockByStore")).rows;
ok(sbs.length === 1 && sbs[0].Store === "Main Warehouse" && sbs[0]["Quantity in Store"] === 24 && sbs[0]["Stock Status"] === STATUS_TEXT.healthy, "Stock by Store rows", sbs);
let low = (await table("LowStock")).rows.filter((x) => x["Product Name"]);
ok(low.length === 0, "Low & Out of Stock empty while healthy", low);

// Idle: no Microsoft call, no run record.
const runs0 = Number((await one("select count(*) n from excel_sync_runs")).n);
const req0 = (await ctl("counters")).requests;
r = await sync({ trigger: "poll" });
ok(r.ok && r.idle && (await ctl("counters")).requests === req0, "idle cycle makes no Microsoft Graph call", r);
ok(Number((await one("select count(*) n from excel_sync_runs")).n) === runs0, "idle cycle is not logged as a run");
ok((await one("select last_success_at > now() - interval '5 seconds' ok from excel_connection")).ok, "idle cycle refreshes the health heartbeat");

// ------------------------------------------------- app movement → workbook --
await remove(3);
const mv = await one("select id, created_at from stock_movements order by id desc limit 1");
r = await sync({ trigger: "poll" });
ok(r.ok && !r.idle && r.stats.history_appended === 1, "a movement in the app is appended to history (exactly one row)", r.stats);
hist = await histRows();
const last = hist.at(-1);
ok(last[HIST.id] === Number(mv.id) && last[HIST.type] === "REMOVE" && last[HIST.change] === -3 && last[HIST.user] === "Ahmed"
  && last[HIST.fromStore] === "Main Warehouse" && last[HIST.at] === formatTime(mv.created_at, TZ).slice(0, 16), "history row content", last);
inv = (await table("Inventory")).rows.find((x) => x[INV.name] === cable);
ok(inv[INV.quantity] === 21 && inv[INV.lastRemoved] === `Ahmed · −3 pcs · Main Warehouse · ${formatTime(mv.created_at, TZ).slice(0, 16)}`, "Inventory: quantity and Last Removed updated", inv);

// Negative stock is impossible: rejected in the database, nothing reaches Excel.
const neg = await remove(500);
r = await sync({ trigger: "poll" });
ok(neg.error && /not enough|insufficient/i.test(neg.error) && r.idle, "removal beyond stock refused by the database; workbook untouched", { neg, r });

// --------------------------------------------------------- stores & low ----
const storeB = (await asUser(ADMIN, "insert into locations (name, kind) values ('Store B', 'warehouse') returning id"))[0].id;
await asUser(ADMIN, "select stock_transfer($1, (select location_id from stock_levels where product_id = $1 and quantity > 0 limit 1), $2, 5)", [cableId, storeB]);
await asUser(ADMIN, "update products set minimum_stock = 25, critical_stock = 10 where id = $1", [cableId]);
r = await sync({ trigger: "poll" });
ok(r.ok, "cycle after transfer + thresholds", r);
sbs = (await table("StockByStore")).rows;
ok(sbs.length === 2 && sbs.find((x) => x.Store === "Store B")?.["Quantity in Store"] === 5 && sbs.find((x) => x.Store === "Main Warehouse")?.["Quantity in Store"] === 16,
  "Stock by Store split after transfer (16 + 5)", sbs);
low = (await table("LowStock")).rows;
ok(low.length === 1 && low[0]["Stock Status"] === STATUS_TEXT.low && low[0]["Available In"] === "Main Warehouse: 16 · Store B: 5", "Low & Out of Stock lists the item with where it is available", low);
sum = (await table("StoreSummary")).rows;
ok(sum.find((s) => s.Store === "Store B")?.["Total Quantity"] === 5, "store summary includes Store B", sum);
hist = await histRows();
const tr = hist.at(-1);
ok(tr[HIST.type] === "TRANSFER" && tr[HIST.fromStore] === "Main Warehouse" && tr[HIST.toStore] === "Store B", "transfer in history with from/to store", tr);

await remove(12); // 21 → 9: critical
r = await sync({ trigger: "poll" });
low = (await table("LowStock")).rows;
ok(low[0]?.["Stock Status"] === STATUS_TEXT.critical, "status turns Critical", low);
await asUser(AHMED, "select stock_remove($1, $2, $3, null, gen_random_uuid())", [cableId, 4, (await one("select location_id from stock_levels where product_id = $1 and quantity > 0 and location_id <> $2", [cableId, storeB])).location_id]);
await asUser(ADMIN, "select stock_remove($1, 5, $2, null, gen_random_uuid())", [cableId, storeB]);
r = await sync({ trigger: "poll" });
low = (await table("LowStock")).rows;
ok(low[0]?.["Stock Status"] === STATUS_TEXT.out && low[0]?.["Available In"] === "None in any store", "status turns Out of Stock (dark red), available nowhere", low);
sbs = (await table("StockByStore")).rows.filter((x) => x.Store);
ok(sbs.length === 0, "Stock by Store emptied when nothing is left", sbs);
ok(sameList((await histRows()).map((h) => h[HIST.id]), await dbIds()), "history still identical to the database");

// --------------------------------------- reliability: duplicates & recovery --
await asUser(ADMIN, "select stock_add($1, 50, null, 'delivery', gen_random_uuid())", [cableId]);
// The append is applied in Excel but the response is lost (timeout): the cycle fails.
await ctl("fail", { count: 1, method: "POST", pathIncludes: "TransactionHistory/rows/add", afterApply: true, status: 504 });
r = await sync({ trigger: "poll" });
ok(r.ok === false, "cycle fails when Graph times out after appending", r);
const cur = await one("select history_cursor, history_rows, next_attempt_at from excel_connection");
r = await sync({ trigger: "poll" });
ok(r.ok, "next cycle succeeds", r);
hist = await histRows();
const ids = hist.map((h) => h[HIST.id]);
ok(sameList(ids, await dbIds()) && new Set(ids).size === ids.length, "no duplicate history row after a lost response", { ids, cur });

// Microsoft unavailable for a while: movements continue in the app, workbook catches up.
await ctl("fail", { count: 50, status: 503 });
for (let i = 0; i < 3; i++) await remove(1);
r = await sync({ trigger: "poll" });
ok(r.ok === false && /503/.test(r.error), "outage: cycle fails and is retried later (backoff)", r.error);
ok((await one("select consecutive_failures, next_attempt_at > now() later from excel_connection")).later, "backoff scheduled after failure");
await ctl("clear-failures");
r = await runSyncCycle({ db, graph, trigger: "poll" }); // respects backoff
ok(r.skipped === "backoff", "worker waits for the backoff period", r);
r = await sync({ trigger: "poll" });
ok(r.ok && r.stats.history_appended === 3, "after the outage, missed movements are recovered in one cycle", r.stats);
ok(sameList((await histRows()).map((h) => h[HIST.id]), await dbIds()), "history identical to the database after recovery");
ok((await table("Inventory")).rows.find((x) => x[INV.name] === cable)[INV.quantity] === (await one("select current_stock from products where id = $1", [cableId])).current_stock,
  "Inventory quantity equals the database after recovery");

// Someone deletes a history row and edits an ID in Excel → the full check repairs it.
await ctl("delete-row", { table: "TransactionHistory", index: 2 });
await ctl("edit", { table: "TransactionHistory", match: { [HIST.id]: (await dbIds())[4] }, set: { [HIST.id]: 999999 } });
r = await sync({ trigger: "webhook" }); // Graph change notification: the workbook was edited
ok(r.ok && r.stats.history_repaired > 0, "tampered history detected (row count / last ID) and rewritten", r.stats);
ok(sameList((await histRows()).map((h) => h[HIST.id]), await dbIds()), "history restored exactly");
// Edits that keep the row count and last ID are found by the periodic full check.
await ctl("edit", { table: "TransactionHistory", match: { [HIST.id]: (await dbIds())[1] }, set: { [HIST.id]: 424242 } });
await ctl("edit", { table: "LowStock", match: { "Product Name": cable }, set: { "Total Quantity": 999 } });
r = await sync({ trigger: "manual" });
ok(r.ok && sameList((await histRows()).map((h) => h[HIST.id]), await dbIds()), "full check repairs an edited Movement ID", r.stats);
ok((await table("LowStock")).rows.length === 0 || (await table("LowStock")).rows[0]["Total Quantity"] !== 999, "full check restores edited report tables");

// Large volume: 1 200 movements → chunked appends, no gaps, no duplicates.
await asUser(ADMIN, "select stock_add($1, 1, null, null, gen_random_uuid()) from generate_series(1, 1200)", [cableId]);
r = await sync({ trigger: "poll" });
ok(r.ok && r.stats.history_appended === 1200, "1 200 new movements appended in chunks", r.stats);
ok(sameList((await histRows()).map((h) => h[HIST.id]), await dbIds()), "history = database after a large append");
r = await sync({ trigger: "poll" });
ok(r.idle, "following cycle is idle again");

// ------------------------------------------------------- Excel input is off --
ok(!(await state()).tables.StockTransactions, "no Stock Transactions sheet: technicians cannot submit stock via Excel");
let denied = await ahmedApi.rpc("excel_set_inbox", { p_enabled: true });
ok(denied.error, "technician cannot turn Excel input on", denied.error?.message);
denied = await ahmedApi.from("excel_connection").update({ inbox_enabled: true }).eq("id", 1);
ok(denied.error || !(await one("select inbox_enabled from excel_connection")).inbox_enabled, "technician cannot change the Excel connection directly", denied.error?.message);
// Inventory quantities typed into Excel are reverted (database wins).
await ctl("edit", { table: "Inventory", match: { [INV.name]: cable }, set: { [INV.quantity]: 7777 } });
r = await sync({ trigger: "webhook" });
ok((await table("Inventory")).rows.find((x) => x[INV.name] === cable)[INV.quantity] !== 7777, "quantity typed into Excel is reverted", r.stats);
ok(!(await q("select 1 from stock_movements where quantity = 7777")).length, "typed quantity never becomes a movement");

// ---------------------------------------------------------------- SharePoint --
const sp = await resolveSharePointDrive(graph, "https://contoso.sharepoint.com/sites/Stores");
ok(sp.driveId === "mock-drive-docs" && sp.library === "Documents", "SharePoint site URL resolves to its document library", sp);
const sp2 = await resolveSharePointDrive(graph, "https://contoso.sharepoint.com/sites/Stores", "stores reports");
ok(sp2.driveId === "mock-drive-stores", "named SharePoint library resolved", sp2);
const bad = await resolveSharePointDrive(graph, "http://evil.example.com/x").then(() => null, (e) => e.message);
ok(bad && /sharepoint\.com/.test(bad), "non-SharePoint site URL refused", bad);
const missing = await resolveSharePointDrive(graph, "https://contoso.sharepoint.com/sites/Stores", "Nope").then(() => null, (e) => e.message);
ok(missing && /not found/.test(missing), "unknown library reported clearly", missing);

ok(item.id && sameList([await one("select count(*)::int n from stock_movements where quantity < 0")].map((x) => x.n), [0]), "no negative quantities anywhere");
ok((await one("select count(*)::int n from products where current_stock < 0")).n === 0, "no negative stock");

console.log(`\n${passes} passed, ${failures} failed`);
console.log(failures ? "EXCEL REPORT TESTS FAILED" : "ALL EXCEL REPORT TESTS PASSED");
server.close(); await pool.end();
process.exit(failures ? 1 : 0);
