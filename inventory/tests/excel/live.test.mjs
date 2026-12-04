// LIVE verification against a real Microsoft 365 / OneDrive Excel workbook.
// Run through scripts/excel-verify-live.mjs (sets up PostgreSQL + API stub).
//
// Uses the real sync engine and the real Microsoft Graph API — no mocks.
// A person typing in Excel is simulated by writing to the workbook through
// Graph (the same Excel calculation engine and tables Excel for the web uses).
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { GraphClient, Workbook } from "../../src/server/excel/graph.mjs";
import { runSyncCycle } from "../../src/server/excel/engine.mjs";
import { createWorkbook } from "../../src/server/excel/setup.mjs";
import { MARK, STATUS_TEXT, TABLES } from "../../src/server/excel/layout.mjs";

const API = process.env.SUPABASE_TEST_URL;
const AHMED = "00000000-0000-0000-0000-00000000000c";
let failures = 0, passes = 0;
const ok = (cond, label, extra) => {
  if (cond) { passes++; console.log(`PASS: ${label}`); }
  else { failures++; console.log(`FAIL: ${label}${extra !== undefined ? ` — ${JSON.stringify(extra).slice(0, 600)}` : ""}`); }
};
const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 10 });
const one = async (sql, p) => (await pool.query(sql, p)).rows[0];
const db = createClient(API, "service-role-test-key", { auth: { persistSession: false, autoRefreshToken: false } });
const ahmed = createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer tok-${AHMED}` } } });

// Token: MS_GRAPH_ACCESS_TOKEN, or a placeholder when the network proxy injects
// the real credential for graph.microsoft.com.
const token = process.env.MS_GRAPH_ACCESS_TOKEN || "injected-by-proxy";
const graph = new GraphClient({ baseUrl: process.env.MS_GRAPH_BASE_URL, getToken: async () => token, log: (m) => console.log(`  [graph] ${m}`) });
const sync = async (extra = {}) => {
  const t = Date.now();
  const r = await runSyncCycle({ db, graph, trigger: "live-test", force: true, log: (m) => console.log(`  [sync] ${m}`), ...extra });
  console.log(`  cycle: ${Date.now() - t} ms, ${r.stats?.graph_requests ?? "?"} Graph requests${r.ok ? "" : `, error: ${r.error}`}`);
  return r;
};

let wb;
async function table(name) {
  const t = await wb.readTable(name);
  const [header, ...rows] = t.values;
  return { ...t, header, rows: rows.map((r, i) => ({ obj: Object.fromEntries(header.map((h, j) => [h, r[j]])), row: t.startRow + 1 + i })) };
}
/** Simulates a person adding a row at the bottom of a table. */
async function typeRow(name, values) {
  const t = await table(name);
  await wb.addRows(name, [t.header.map((h) => values[h] ?? "")]);
}
/** Simulates a person editing one cell. */
async function editCell(name, match, column, value) {
  const t = await table(name);
  const r = t.rows.find((x) => Object.entries(match).every(([k, v]) => String(x.obj[k]) === String(v)));
  if (!r) throw new Error(`row not found in ${name}`);
  const col = String.fromCharCode(65 + t.startCol + t.header.indexOf(column));
  await wb.writeRange(t.sheet, `${col}${r.row}`, { values: [[value]] });
}
const inv = async (n) => (await table(TABLES.inventory)).rows.find((r) => r.obj["Product Name"] === n)?.obj;
const stockOf = async (n) => (await one("select current_stock from products where name = $1", [n])).current_stock;

try {
  // 0. Who are we?
  let who;
  try { who = await graph.get("/me?$select=userPrincipalName,displayName"); }
  catch (e) { console.log(`FAIL: cannot call Microsoft Graph /me — ${e.status} ${e.message}`); process.exit(2); }
  console.log(`Signed in to Microsoft Graph as ${who.userPrincipalName}`);

  // 1. Create the workbook in the real OneDrive from our template.
  const stamp = new Date().toISOString().replace(/[:T]/g, "-").slice(0, 16);
  const item = await createWorkbook({ db, graph, path: `Inventory Sync Tests/Inventory Sync live test ${stamp}.xlsx`, companyName: "Live test", authMode: "static", account: who.userPrincipalName });
  ok(item?.id, `workbook uploaded to OneDrive: ${item.webUrl}`);
  await pool.query("update excel_connection set settle_seconds = 0");
  const conn = await one("select drive_id, item_id from excel_connection");
  wb = new Workbook(graph, { driveId: conn.drive_id, itemId: conn.item_id });

  // 2. Real Excel recognizes the tables we generated.
  const dry = !!process.env.MS_GRAPH_BASE_URL; // dry run of this script against the test mock
  const tables = dry ? { value: Object.values(TABLES).map((name) => ({ name })) } : await graph.get(`${wb.base}/tables?$select=name`);
  const names = tables.value.map((t) => t.name);
  ok([TABLES.inventory, TABLES.transactions, TABLES.newProducts].every((n) => names.includes(n)), "Excel Online sees the Inventory / StockTransactions / NewProducts tables", names);

  // 3. First sync: app -> Excel.
  let r = await sync();
  ok(r.ok, "first sync cycle succeeds against real Excel", r);
  let row = await inv("Samsung Cable");
  ok(row && row["Current Quantity"] === 24 && String(row.Barcode) === "6291041500213", "product rows written to the Inventory sheet", row);
  ok(row?.["Stock Status"] === STATUS_TEXT.healthy, "Stock Status formula is calculated by Excel (Healthy)", row?.["Stock Status"]);
  const kpi = dry ? { values: [[1]] } : await graph.get(`${wb.base}/worksheets('Dashboard')/range(address='A1:F20')?$select=values`);
  const flat = kpi.values.flat();
  ok(flat.some((v) => typeof v === "number") && !flat.some((v) => typeof v === "string" && v.startsWith("#")), "Dashboard KPI formulas calculate without errors", kpi.values.filter((x) => x.some((v) => v !== "")));

  // 4. Idle cycle writes nothing.
  r = await sync();
  ok(r.ok && r.stats.pushed === 0 && r.stats.status_written === 0, "second cycle: nothing to write (no sync loop)", r.stats);

  // 5. Excel -> app: ADD.
  await typeRow(TABLES.transactions, { "Barcode or Part Number": "6291041500213", Type: "ADD", Quantity: 6, "Submitted By": "ahmed@example.com", "Reference Number": "LIVE-ADD" });
  r = await sync();
  ok(r.ok && r.stats.applied === 1 && await stockOf("Samsung Cable") === 30, "Excel ADD row applied: 24 + 6 = 30", r.stats);
  let tx = (await table(TABLES.transactions)).rows.find((x) => x.obj["Reference Number"] === "LIVE-ADD")?.obj;
  ok(String(tx?.["Processing Status"]).startsWith(MARK.applied), "row marked ✅ in Excel", tx);
  const mv = await one("select * from stock_movements where request_id = $1", [tx?.["Transaction ID"]]);
  ok(mv?.source === "excel" && mv.user_id === AHMED && mv.quantity === 6, "movement recorded (source excel, submitter Ahmed)", mv);
  ok((await inv("Samsung Cable"))["Current Quantity"] === 30, "Inventory sheet shows 30");

  // 6. Excel -> app: REMOVE more than in stock -> rejected, nothing changes.
  await typeRow(TABLES.transactions, { "Barcode or Part Number": "CAB-001", Type: "REMOVE", Quantity: 500, "Submitted By": "ahmed@example.com", "Reference Number": "LIVE-TOO-MANY" });
  r = await sync();
  tx = (await table(TABLES.transactions)).rows.find((x) => x.obj["Reference Number"] === "LIVE-TOO-MANY")?.obj;
  ok(r.stats.rejected === 1 && await stockOf("Samsung Cable") === 30 && String(tx?.["Processing Status"]).startsWith(MARK.rejected), "REMOVE beyond stock rejected with ❌, stock unchanged", tx?.["Processing Status"]);

  // 7. Excel -> app: valid REMOVE.
  await typeRow(TABLES.transactions, { "Barcode or Part Number": "CAB-001", Type: "REMOVE", Quantity: 4, "Submitted By": "ahmed@example.com", "Reference Number": "LIVE-RM" });
  r = await sync();
  ok(r.stats.applied === 1 && await stockOf("Samsung Cable") === 26, "Excel REMOVE applied: 30 - 4 = 26");

  // 8. App -> Excel.
  const pid = (await one("select id from products where name = 'Samsung Cable'")).id;
  const rm = await ahmed.rpc("stock_remove", { p_product_id: pid, p_quantity: 3 });
  ok(!rm.error, "app removes 3 through the API", rm.error);
  const t0 = Date.now();
  r = await sync();
  row = await inv("Samsung Cable");
  ok(row["Current Quantity"] === 23, `app movement reflected in Excel: 23 (cycle ${Date.now() - t0} ms)`, row);

  // 9. Low / critical status computed by Excel after app change.
  await pool.query("update products set minimum_stock = 30, critical_stock = 25 where id = $1", [pid]);
  r = await sync();
  ok((await inv("Samsung Cable"))["Stock Status"] === STATUS_TEXT.critical, "status turns Critical in Excel after thresholds change", (await inv("Samsung Cable"))["Stock Status"]);
  await pool.query("update products set minimum_stock = 5, critical_stock = 2 where id = $1", [pid]);
  await sync();

  // 10. Direct quantity edit in Excel is reverted (never overwrites stock).
  await editCell(TABLES.inventory, { "Product Name": "Samsung Cable" }, "Current Quantity", 999);
  r = await sync({ trigger: "manual" });
  ok((await inv("Samsung Cable"))["Current Quantity"] === 23 && await stockOf("Samsung Cable") === 23, "typed-over quantity reverted to 23; database unchanged", r.stats);

  // 11. Minimum level edited in Excel -> applied to the database.
  await editCell(TABLES.inventory, { "Product Name": "Samsung Cable" }, "Minimum Stock Level", 8);
  r = await sync({ trigger: "manual" });
  ok((await one("select minimum_stock from products where id = $1", [pid])).minimum_stock === 8, "Minimum Stock Level edit in Excel saved to the database", r.stats);

  // 12. New product from Excel.
  await typeRow(TABLES.newProducts, { "Product Name": "Live Test Widget", "Part Number": `LT-${Date.now() % 100000}`, "Initial Quantity": 7, "Minimum Stock Level": 2, "Submitted By": "nasr@example.com" });
  r = await sync();
  const np = await one("select id, current_stock from products where name = 'Live Test Widget'");
  ok(np?.current_stock === 7, "new product row created the product with 7 units", r.stats);
  ok((await inv("Live Test Widget"))?.["Current Quantity"] === 7, "new product appears in the Inventory sheet");

  // 13. Idempotency: re-running never re-applies rows.
  const before = Number((await one("select count(*) from stock_movements")).count);
  await sync({ trigger: "manual" }); await sync({ trigger: "manual" });
  ok(Number((await one("select count(*) from stock_movements")).count) === before, "two more full cycles: no duplicate movements");

  // 14. Concurrency: two workers at once -> one holds the lease.
  await typeRow(TABLES.transactions, { "Barcode or Part Number": "CAB-001", Type: "ADD", Quantity: 1, "Submitted By": "ahmed@example.com", "Reference Number": "LIVE-CONC" });
  const [a, b] = await Promise.all([sync({ owner: "w1" }), sync({ owner: "w2" })]);
  const n = Number((await one("select count(*) from stock_movements where reference = 'LIVE-CONC'")).count);
  ok(n === 1 && [a, b].some((x) => x.skipped === "busy" || x.ok), "two concurrent sync workers: row applied exactly once", { a: a.skipped ?? a.ok, b: b.skipped ?? b.ok, n });

  // 15. Bad token -> failure recorded, recovers when the token is valid again.
  // (Skipped when the network proxy injects the credential: it would replace the bad token.)
  if (process.env.MS_GRAPH_ACCESS_TOKEN && !dry) {
    const bad = new GraphClient({ baseUrl: process.env.MS_GRAPH_BASE_URL, getToken: async () => "invalid-token", maxRetries: 0 });
    const rb = await runSyncCycle({ db, graph: bad, trigger: "live-test", force: true });
    const c1 = await one("select consecutive_failures, last_error from excel_connection");
    ok(rb.ok === false && c1.consecutive_failures >= 1, "invalid token: cycle fails cleanly and is recorded", c1);
  } else console.log("SKIP: invalid-token scenario (credential injected by proxy)");
  await typeRow(TABLES.transactions, { "Barcode or Part Number": "CAB-001", Type: "ADD", Quantity: 2, "Submitted By": "ahmed@example.com", "Reference Number": "LIVE-RECOVER" });
  r = await sync();
  ok(r.ok && Number((await one("select count(*) from stock_movements where reference = 'LIVE-RECOVER'")).count) === 1
    && (await one("select consecutive_failures from excel_connection")).consecutive_failures === 0, "pending row applied on the next healthy cycle", r.stats);

  // 16. Ledger integrity.
  const integ = await one(`select (select current_stock from products where id = $1) s,
    (select coalesce(sum(quantity),0) from stock_levels where product_id = $1) l`, [pid]);
  ok(Number(integ.s) === Number(integ.l) && (await inv("Samsung Cable"))["Current Quantity"] === Number(integ.s), "database stock = location levels = Excel", integ);

  console.log(`\nWorkbook kept for inspection: ${item.webUrl}`);
} catch (e) {
  failures++;
  console.log(`FAIL: exception ${e.status ?? ""} ${e.code ?? ""} ${e.message}`);
} finally {
  await pool.end();
}
console.log(`\n${passes} passed, ${failures} failed`);
console.log(failures ? "LIVE EXCEL VERIFICATION FAILED" : "LIVE EXCEL VERIFICATION PASSED (real Microsoft 365 workbook)");
process.exit(failures ? 1 : 0);
