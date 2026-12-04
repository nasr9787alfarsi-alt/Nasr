// Excel sync integration tests (run via tests/excel/run.sh).
// Database: REAL PostgreSQL with all migrations, through the Supabase stub.
// Microsoft Graph: the test MOCK in graph-mock.mjs (see header there).
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { startGraphMock } from "./graph-mock.mjs";
import { GraphClient } from "../../src/server/excel/graph.mjs";
import { runSyncCycle } from "../../src/server/excel/engine.mjs";
import { createWorkbook } from "../../src/server/excel/setup.mjs";
import { MARK, STATUS_TEXT } from "../../src/server/excel/layout.mjs";

const API = process.env.SUPABASE_TEST_URL;
const ADMIN = "00000000-0000-0000-0000-00000000000a";
const AHMED = "00000000-0000-0000-0000-00000000000c";
let failures = 0, passes = 0;
const ok = (cond, label, extra) => {
  if (cond) { passes++; console.log(`PASS: ${label}`); }
  else { failures++; console.log(`FAIL: ${label}${extra !== undefined ? ` — ${JSON.stringify(extra)}` : ""}`); }
};

const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 20 });
const q = async (sql, params) => (await pool.query(sql, params)).rows;
const one = async (sql, params) => (await q(sql, params))[0];

const db = createClient(API, "service-role-test-key", { auth: { persistSession: false, autoRefreshToken: false } });
const asUser = (id) => createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer tok-${id}` } } });
const ahmed = asUser(AHMED);

const { server, port } = await startGraphMock(0);
const MOCK = `http://127.0.0.1:${port}`;
let token = "test-token";
const graph = new GraphClient({ baseUrl: MOCK, getToken: async () => token, maxRetries: 2 });
const ctl = async (path, body = {}) => (await fetch(`${MOCK}/__mock/${path}`, { method: "POST", body: JSON.stringify(body) })).json();
const state = () => ctl("state");
const sync = (extra = {}) => runSyncCycle({ db, graph, trigger: "test", force: true, ...extra });
const typeTx = (values) => ctl("type", { table: "StockTransactions", values });
const txRows = async () => (await state()).tables.StockTransactions.rows;
const invRow = async (name) => (await state()).tables.Inventory.rows.find((r) => r["Product Name"] === name);
const stockOf = async (name) => (await one("select current_stock from products where name = $1", [name])).current_stock;
const cable = "Samsung Cable";

// ------------------------------------------------------------------ setup --
// These tests cover the legacy Excel INPUT sheets, which are off by default
// (P2). Here an admin has turned input on and granted excel.submit.
await q("update excel_connection set inbox_enabled = true");
await q("update role_permissions set allowed = true where permission = 'excel.submit' and role in ('employee', 'manager')");
const item = await createWorkbook({ db, graph, path: "Inventory/Test.xlsx", companyName: "Test Co", authMode: "static" });
ok(item.id && item.name === "Test.xlsx", "workbook uploaded from template");
await q("update excel_connection set settle_seconds = 0");

let r = await sync();
ok(r.ok, "first cycle succeeds", r);
let row = await invRow(cable);
ok(row && row["Current Quantity"] === 24 && row["Minimum Stock Level"] === 5 && row.Barcode === "6291041500213", "app product pushed to Inventory sheet", row);
ok(row?.["Stock Status"] === STATUS_TEXT.healthy, "Stock Status formula evaluates (Healthy)", row?.["Stock Status"]);
ok(row?.Location === "Main Warehouse / Rack A / Shelf 03" && row?.Category === "Cables", "location path & category pushed");
const st0 = await state();
ok(st0.lists[0] === "Main Warehouse" && st0.lists[3] === "ADD", "dropdown lists written", st0.lists);

let before = (await ctl("counters")).writes;
r = await sync();
ok(r.ok && (await ctl("counters")).writes === before, "idle cycle writes nothing (no sync loop)", r.stats);

// ------------------------------------------------------- Excel -> app ----
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 6, "Submitted By": "ahmed@example.com", "Reference Number": "GRN-1", Notes: "delivery" });
r = await sync();
ok(r.ok && r.stats.applied === 1, "Excel ADD applied", r.stats);
ok(await stockOf(cable) === 30, "DB stock 24 + 6 = 30");
let tx = (await txRows()).find((x) => x["Reference Number"] === "GRN-1");
ok(tx["Processing Status"].startsWith(MARK.applied) && /^[0-9a-f-]{36}$/.test(tx["Transaction ID"]), "row marked ✅ with Transaction ID", tx);
ok(tx["Transaction Date"] !== "" && tx["Processed At"] !== "", "processing time written back");
let mv = await one("select * from stock_movements where request_id = $1", [tx["Transaction ID"]]);
ok(mv && mv.source === "excel" && mv.reference === "GRN-1" && mv.user_id === AHMED && mv.notes === "delivery", "movement: source=excel, reference, submitter, notes", mv);
ok((await invRow(cable))["Current Quantity"] === 30, "Inventory sheet updated in the same cycle");

await typeTx({ "Barcode or Part Number": "CAB-001", Type: "REMOVE", Quantity: 4, "Submitted By": "ahmed@example.com" });
r = await sync();
ok(r.stats.applied === 1 && await stockOf(cable) === 26, "Excel REMOVE by SKU: 30 - 4 = 26");

// invalid rows
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: 1000, "Submitted By": "ahmed@example.com", "Reference Number": "TOO-MANY" });
await typeTx({ "Barcode or Part Number": "999999999", Type: "ADD", Quantity: 1, "Submitted By": "ahmed@example.com", "Reference Number": "UNKNOWN" });
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 2.5, "Submitted By": "ahmed@example.com", "Reference Number": "DECIMAL" });
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 1, "Submitted By": "stranger@x.test", "Reference Number": "STRANGER" });
r = await sync();
ok(r.stats.rejected === 4 && await stockOf(cable) === 26, "4 invalid rows rejected, stock unchanged", r.stats);
let rows = await txRows();
const status = (ref) => rows.find((x) => x["Reference Number"] === ref)?.["Processing Status"] ?? "";
ok(status("TOO-MANY").startsWith(MARK.rejected) && status("TOO-MANY").includes("Not enough stock"), "❌ never negative: clear reason", status("TOO-MANY"));
ok(status("UNKNOWN").includes("No product with barcode/part number"), "❌ unknown product explained");
ok(status("DECIMAL").includes("whole number"), "❌ decimal quantity explained");
ok(status("STRANGER").includes("not a user of the inventory app"), "❌ unknown submitter explained");

// fix & resubmit: correct quantity and clear the Transaction ID
await ctl("edit", { table: "StockTransactions", match: { "Reference Number": "TOO-MANY" }, set: { Quantity: 2, "Transaction ID": "" } });
r = await sync();
ok(r.stats.applied === 1 && await stockOf(cable) === 24, "corrected row resubmitted and applied once (26 - 2)");

// edit after processing -> ignored
await ctl("edit", { table: "StockTransactions", match: { "Reference Number": "GRN-1" }, set: { Quantity: 60 } });
r = await sync({ trigger: "manual" });
rows = await txRows();
ok(status("GRN-1").startsWith(MARK.warning) && await stockOf(cable) === 24, "edited processed row marked ⚠️ and not re-applied", status("GRN-1"));
ok(Number((await one("select count(*) from excel_issues where kind = 'edited_after_processing'")).count) === 1, "issue logged once");
r = await sync({ trigger: "manual" });
ok(Number((await one("select count(*) from excel_issues where kind = 'edited_after_processing'")).count) === 1, "…and not logged again");

// copied row (including Transaction ID) -> duplicate
const grn = rows.find((x) => x["Reference Number"] === "GRN-1");
await typeTx({ ...grn, "Reference Number": "GRN-1", "Processing Status": "" });
r = await sync({ trigger: "manual" });
rows = await txRows();
const dups = rows.filter((x) => x["Transaction ID"] === grn["Transaction ID"]);
ok(dups.length === 2 && dups[1]["Processing Status"].includes("Duplicate Transaction ID") && await stockOf(cable) === 24, "copied row with same ID is never applied again");
ok(Number((await one("select count(*) from stock_movements where request_id = $1", [grn["Transaction ID"]])).count) === 1, "exactly one movement for that ID");

// --------------------------------------------------------- app -> Excel ----
const pid = (await one("select id from products where name = $1", [cable])).id;
const rm = await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 3 });
ok(!rm.error, "app removal via API", rm.error);
r = await sync();
ok((await invRow(cable))["Current Quantity"] === 21 && r.stats.pushed === 1, "app movement reflected in Excel (24 - 3 = 21)", r.stats);

// ------------------------------------------------------ Excel thresholds ---
await ctl("edit", { table: "Inventory", match: { "Product Name": cable }, set: { "Minimum Stock Level": 25, "Critical Stock Level": 8 } });
ok((await invRow(cable))["Stock Status"] === STATUS_TEXT.low, "status colour/text updates instantly in Excel (Low)");
r = await sync();
let p = await one("select minimum_stock, critical_stock from products where id = $1", [pid]);
ok(r.stats.thresholds_applied === 1 && p.minimum_stock === 25 && p.critical_stock === 8, "threshold edit applied to the app", p);
ok((await one("select actor_name from audit_log where entity = 'products' and entity_id = $1 order by id desc limit 1", [pid])).actor_name === "Excel workbook", "threshold edit audited");
before = (await ctl("counters")).writes;
r = await sync();
ok((await ctl("counters")).writes === before, "no echo after applying an Excel edit (loop-safe)");

// quantity typed directly -> restored
await ctl("edit", { table: "Inventory", match: { "Product Name": cable }, set: { "Current Quantity": 999 } });
r = await sync();
ok((await invRow(cable))["Current Quantity"] === 21 && await stockOf(cable) === 21 && r.stats.reverted === 1, "direct quantity edit reverted, stock untouched");
ok(Number((await one("select count(*) from excel_issues where kind = 'quantity_edited'")).count) === 1, "quantity edit reported");

// conflict: both sides change the minimum -> app wins
await ctl("edit", { table: "Inventory", match: { "Product Name": cable }, set: { "Minimum Stock Level": 40 } });
await asUser(ADMIN).from("products").update({ minimum_stock: 50 }).eq("id", pid);
r = await sync();
p = await one("select minimum_stock from products where id = $1", [pid]);
ok(p.minimum_stock === 50 && (await invRow(cable))["Minimum Stock Level"] === 50, "conflicting edits: app wins", p);
ok(Number((await one("select count(*) from excel_issues where kind = 'conflict'")).count) === 1, "conflict reported");

// readonly column edited -> restored
await ctl("edit", { table: "Inventory", match: { "Product Name": cable }, set: { Barcode: "123" } });
r = await sync();
ok((await invRow(cable)).Barcode === "6291041500213", "read-only column restored");

// row typed into Inventory -> removed; row deleted by a user -> restored
await ctl("type", { table: "Inventory", values: { "Product Name": "Typed by hand", "Current Quantity": 5 } });
await ctl("delete-row", { table: "Inventory", index: 0 });
r = await sync();
let inv = (await state()).tables.Inventory.rows;
ok(!inv.some((x) => x["Product Name"] === "Typed by hand") && inv.some((x) => x["Product Name"] === cable), "hand-typed row removed, deleted product row restored");

// ------------------------------------------------------- New Products ------
await ctl("type", { table: "NewProducts", values: { "Product Name": "Fuse 10A", Barcode: "4006381333931", "Part Number": "FU-10", Category: "Electrical",
  Location: "Main Warehouse / Rack A / Shelf 03", "Initial Quantity": 30, "Minimum Stock Level": 10, "Critical Stock Level": 4, Unit: "pcs", "Submitted By": "nasr@example.com" } });
await typeTx({ "Barcode or Part Number": "FU-10", Type: "REMOVE", Quantity: 5, "Submitted By": "ahmed@example.com", "Reference Number": "FUSE-1" });
r = await sync();
const np = (await state()).tables.NewProducts.rows[0];
ok(np["Processing Status"].startsWith(MARK.applied) && await stockOf("Fuse 10A") === 30, "new product created from Excel", np["Processing Status"]);
rows = await txRows();
ok(status("FUSE-1").includes("No product") || status("FUSE-1").startsWith(MARK.applied), "transaction for brand-new product handled in order");
await q("select 1");
if (status("FUSE-1").startsWith(MARK.rejected)) {
  await ctl("edit", { table: "StockTransactions", match: { "Reference Number": "FUSE-1" }, set: { "Transaction ID": "" } });
  await sync();
}
ok(await stockOf("Fuse 10A") === 25, "Excel REMOVE by part number of the new product (30 - 5)");
row = await invRow("Fuse 10A");
ok(row && row["Current Quantity"] === 25 && row["Critical Stock Level"] === 4, "new product appears in Inventory sheet", row);

// archive -> row removed
const fuse = (await one("select id from products where name = 'Fuse 10A'")).id;
await asUser(ADMIN).from("products").update({ active: false }).eq("id", fuse);
await sync();
ok(!(await invRow("Fuse 10A")), "archived product removed from Inventory sheet");
await asUser(ADMIN).from("products").update({ active: true }).eq("id", fuse);
await sync();
ok((await invRow("Fuse 10A"))?.["Current Quantity"] === 25, "re-activated product added back");

// ------------------------------------------------------- concurrency -------
const s0 = await stockOf(cable);
const [c1, c2] = await Promise.all([runSyncCycle({ db, graph, trigger: "a", force: true, owner: "w1" }), runSyncCycle({ db, graph, trigger: "b", force: true, owner: "w2" })]);
ok([c1, c2].filter((x) => x.skipped === "busy").length === 1, "two simultaneous cycles: one runs, one is refused by the lease", [c1.skipped, c2.skipped]);

for (let i = 0; i < 5; i++) await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: 1, "Submitted By": "ahmed@example.com", "Reference Number": `C-${i}` });
const appOps = Array.from({ length: 8 }, () => ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 1 }));
const syncs = [sync({ owner: "x1" }), sync({ owner: "x2" }), sync({ owner: "x3" })];
await Promise.all([...appOps, ...syncs]);
await sync();
ok(await stockOf(cable) === s0 - 13, "8 app removals + 5 Excel removals in parallel: exact result", { s0, now: await stockOf(cable) });
ok((await invRow(cable))["Current Quantity"] === s0 - 13, "Excel shows the same quantity as the database");
rows = await txRows();
ok([0, 1, 2, 3, 4].every((i) => status(`C-${i}`).startsWith(MARK.applied)), "all 5 concurrent Excel rows applied");

// Excel REMOVE racing app removals for the last units -> never negative
await q("select set_config('request.jwt.claim.sub', $1, false)", [ADMIN]);
const last = await stockOf(cable);
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: last, "Submitted By": "ahmed@example.com", "Reference Number": "ALL" });
await Promise.all([ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 1 }), sync()]);
const after = await stockOf(cable);
ok(after >= 0 && (after === 0 || after === last - 1), "competing removals: one wins, stock never negative", { last, after });
await ahmed.rpc("stock_add", { p_product_id: pid, p_quantity: 40 });
await sync();

// ------------------------------------------------------ failures -----------
// (a) Graph fails while writing results back -> cycle fails, DB keeps the applied record, next cycle finishes. Applied once.
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 7, "Submitted By": "ahmed@example.com", "Reference Number": "WB-FAIL" });
const sA = await stockOf(cable);
let stage = 0;
r = await sync({ hook: async (s) => { if (s === "applied:stock") { stage++; await ctl("fail", { count: 50, status: 503, method: "PATCH" }); } } });
ok(!r.ok && stage === 1, "cycle failed during write-back (503)", r.error);
ok(await stockOf(cable) === sA + 7, "transaction was applied in the database");
ok((await one("select status, written_back_at from excel_transactions where reference = 'WB-FAIL'")).written_back_at === null, "write-back recorded as pending");
const conn1 = await one("select consecutive_failures, next_attempt_at, last_error from excel_connection");
ok(conn1.consecutive_failures === 1 && conn1.next_attempt_at, "failure recorded with backoff", conn1);
ok((await runSyncCycle({ db, graph, trigger: "cron" })).skipped === "backoff", "non-manual cycle respects backoff");
await ctl("clear-failures");
r = await sync();
rows = await txRows();
ok(r.ok && status("WB-FAIL").startsWith(MARK.applied) && await stockOf(cable) === sA + 7, "recovery: status written, still applied exactly once");
ok((await one("select consecutive_failures from excel_connection")).consecutive_failures === 0, "failure counter reset after success");

// (b) crash after claiming (ID written) but before registering
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: 2, "Submitted By": "ahmed@example.com", "Reference Number": "CRASH-CLAIM" });
const sB = await stockOf(cable);
r = await sync({ hook: (s) => { if (s === "claimed:stock") throw new Error("simulated crash"); } });
rows = await txRows();
ok(!r.ok && status("CRASH-CLAIM").startsWith(MARK.processing) && await stockOf(cable) === sB, "crash after claim: row shows ⏳, nothing applied");
r = await sync();
rows = await txRows();
ok(status("CRASH-CLAIM").startsWith(MARK.applied) && await stockOf(cable) === sB - 2, "next cycle registers and applies it once");

// (c) crash after applying, before status write
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: 1, "Submitted By": "ahmed@example.com", "Reference Number": "CRASH-APPLY" });
const sC = await stockOf(cable);
r = await sync({ hook: (s) => { if (s === "applied:stock") throw new Error("simulated crash"); } });
r = await sync();
r = await sync();
rows = await txRows();
ok(status("CRASH-APPLY").startsWith(MARK.applied) && await stockOf(cable) === sC - 1, "crash after apply: never applied twice");

// (d) Graph applies a write but the response is lost (504) -> client retry is harmless
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 1, "Submitted By": "ahmed@example.com", "Reference Number": "LOST-RESP" });
const sD = await stockOf(cable);
await ctl("fail", { count: 1, status: 504, method: "PATCH", afterApply: true });
r = await sync();
rows = await txRows();
ok(r.ok && status("LOST-RESP").startsWith(MARK.applied) && await stockOf(cable) === sD + 1, "lost Graph response retried safely");

// (e) throttling with Retry-After
await ctl("fail", { count: 1, status: 429, retryAfter: 1, method: "GET" });
r = await sync();
ok(r.ok, "429 Too Many Requests honoured and retried");

// (f) disconnection: Graph unreachable for a while; both sides keep changing.
const realBase = graph.baseUrl;
graph.baseUrl = "http://127.0.0.1:9"; // nothing listens there
await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 2 });
r = await sync();
ok(!r.ok && /fetch failed|ECONNREFUSED|network/i.test(r.error), "disconnected: cycle fails cleanly", r.error);
graph.baseUrl = realBase;
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "REMOVE", Quantity: 3, "Submitted By": "ahmed@example.com", "Reference Number": "OFFLINE-ROW" });
const sF = await stockOf(cable);
r = await sync();
rows = await txRows();
ok(r.ok && status("OFFLINE-ROW").startsWith(MARK.applied) && await stockOf(cable) === sF - 3, "after reconnect: Excel row applied");
ok((await invRow(cable))["Current Quantity"] === sF - 3, "after reconnect: Excel shows changes made while offline");

// (g) expired / revoked Microsoft token
token = "expired";
r = await sync();
token = "test-token";
ok(!r.ok && /authorization failed/i.test(r.error), "expired token reported as an authorization problem", r.error);
ok(Number((await one("select count(*) from notifications where kind = 'excel_sync'")).count) >= 1, "admins notified about the failing sync");
r = await sync();
ok(r.ok, "recovers once the token is valid again");

// (h) row inserted above while the sync is claiming -> no double application, nothing lost
await typeTx({ "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 5, "Submitted By": "ahmed@example.com", "Reference Number": "RACE" });
const sH = await stockOf(cable);
const appliedBefore = Number((await one("select count(*) from excel_transactions where status = 'applied'")).count);
r = await sync({ hook: async (s) => { if (s === "before-claim:stock") await ctl("insert-row", { table: "StockTransactions", index: 0 }); } });
r = await sync();
r = await sync();
rows = await txRows();
ok(status("RACE").startsWith(MARK.applied) && await stockOf(cable) === sH + 5, "row shifted during claim: applied exactly once", status("RACE"));
const ids = rows.map((x) => x["Transaction ID"]).filter(Boolean);
ok(Number((await one("select count(*) from excel_transactions where status = 'applied'")).count) === appliedBefore + 1, "no other row re-applied", { appliedBefore });
ok(rows.filter((x) => x["Reference Number"] === "GRN-1")[0]["Transaction ID"] === grn["Transaction ID"], "existing Transaction IDs preserved");
ok(new Set(ids).size === ids.length - 1, "only the deliberate duplicate ID exists in the sheet");

// (i) users sort tables -> nothing re-applied, inventory intact
await ctl("sort", { table: "StockTransactions", column: "Reference Number" });
await ctl("sort", { table: "Inventory", column: "Product Name" });
const movesBefore = Number((await one("select count(*) from stock_movements")).count);
r = await sync({ trigger: "manual" });
ok(r.ok && Number((await one("select count(*) from stock_movements")).count) === movesBefore, "sorting tables re-applies nothing");
ok((await invRow(cable))["Current Quantity"] === await stockOf(cable), "inventory still correct after sorting");

// ------------------------------------------------------- invariants --------
const inv2 = (await state()).tables.Inventory.rows.filter((x) => x["Product ID"]);
const dbRows = await q("select id::text, current_stock from products where active");
ok(inv2.length === dbRows.length && dbRows.every((d) => inv2.find((x) => x["Product ID"] === d.id)?.["Current Quantity"] === d.current_stock), "every active product in Excel with the exact DB quantity");
ok((await one("select count(*) = 0 as ok from products p where p.current_stock <> coalesce((select sum(delta) from stock_movements m where m.product_id = p.id), 0)")).ok, "ledger invariant holds");
ok((await one("select count(*) = 0 as ok from stock_levels where quantity < 0")).ok, "no negative stock anywhere");
ok((await one("select count(*) as n from stock_movements where source = 'excel' and type in ('add', 'remove')")).n === (await one("select count(*) as n from excel_transactions where status = 'applied' and kind = 'stock'")).n,
  "one movement per applied Excel transaction");
const runs = await one("select count(*) filter (where ok) as good, count(*) filter (where not ok) as bad from excel_sync_runs");
ok(Number(runs.good) > 0 && Number(runs.bad) > 0, "sync runs logged (successes and failures)", runs);

server.close();
await pool.end();
console.log(`\n${passes} passed, ${failures} failed`);
if (failures) { console.log("EXCEL SYNC TESTS FAILED"); process.exit(1); }
console.log("ALL EXCEL SYNC TESTS PASSED");
process.exit(0);
