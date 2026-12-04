/**
 * Browser E2E: drives the production build like a warehouse worker would.
 * Chromium's fake camera streams a video of an EAN-13 label; the real scanner
 * component decodes it (ZXing WASM path, same as iPhone Safari).
 */
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import pg from "pg";

const require = createRequire(import.meta.url);
const { chromium, devices } = require("playwright");
const APP = process.env.APP_URL;
const SHOTS = process.env.SHOTS;
mkdirSync(SHOTS, { recursive: true });

const db = new pg.Client({ database: "postgres", user: "postgres" });
await db.connect();
const stock = async () => (await db.query("select current_stock from products where sku = 'CAB-001'")).rows[0].current_stock;

let failures = 0;
const ok = (c, label, extra) => { console.log(`${c ? "PASS" : "FAIL"}: ${label}${!c && extra !== undefined ? ` — ${JSON.stringify(extra)}` : ""}`); if (!c) failures++; };

const browser = await chromium.launch({
  args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", `--use-file-for-fake-video-capture=${process.env.CAMERA}`],
});
const ctx = await browser.newContext({ ...devices["iPhone 13"], permissions: ["camera"] });
const page = await ctx.newPage();
page.on("pageerror", (e) => console.log("pageerror:", e.message));

async function login(email) {
  await page.goto(`${APP}/login`);
  await page.fill('input[type="email"]', email);
  await page.fill('input[type="password"]', "test-password");
  await page.click('button[type="submit"]');
  await page.waitForURL(`${APP}/`, { timeout: 15000 });
}

try {
  // ---------------------------------------------------- employee flow -----
  await login("ahmed@example.com");
  await page.getByText("Inventory dashboard").waitFor();
  ok(true, "employee signs in and sees dashboard");
  await page.screenshot({ path: `${SHOTS}/01-dashboard-mobile.png` });

  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(overflow <= 0, "mobile page fits the screen width (no sideways scrolling)", `overflow ${overflow}px`);
  ok((await stock()) === 24, "starting stock 24");
  await page.goto(`${APP}/scan`);
  const t0 = Date.now();
  await page.getByText("Samsung Cable").waitFor({ timeout: 20000 });
  ok(true, `camera scan of EAN-13 found product in ${Date.now() - t0} ms`);
  await page.screenshot({ path: `${SHOTS}/02-scan-found.png` });

  await page.getByRole("button", { name: "REMOVE" }).click();
  await page.getByText("How many?").or(page.getByText("Quantity")).first().waitFor();
  await page.screenshot({ path: `${SHOTS}/03-remove-sheet.png` });
  const confirm = page.getByRole("button", { name: /CONFIRM −1/ });
  await confirm.dblclick(); // double tap must not double-remove
  await page.getByText("Done").waitFor();
  await page.screenshot({ path: `${SHOTS}/04-remove-done.png` });
  ok((await stock()) === 23, "REMOVE 1: 24 → 23 (double tap applied once)");
  const mv = (await db.query("select user_name, type, quantity, stock_before, stock_after from stock_movements order by id desc limit 1")).rows[0];
  ok(mv.user_name === "Ahmed" && mv.type === "remove" && mv.quantity === 1 && mv.stock_before === 24 && mv.stock_after === 23, `movement recorded: ${JSON.stringify(mv)}`);
  const audit = (await db.query("select summary from audit_log where action = 'stock.remove' order by id desc limit 1")).rows[0];
  ok(audit?.summary.startsWith("Ahmed removed 1 unit from Samsung Cable"), `audit: ${audit?.summary}`);
  await page.getByRole("button", { name: "OK" }).click();

  // Quick scan: camera keeps seeing the SAME label -> must count exactly once.
  await page.goto(`${APP}/scan/quick`);
  await page.getByText("QUICK SCAN", { exact: true }).waitFor();
  await page.getByText("23", { exact: false }).last().waitFor({ timeout: 1 }).catch(() => {});
  await page.waitForFunction(() => document.body.innerText.includes("→"), null, { timeout: 20000 });
  await page.waitForTimeout(5000); // label stays in view for 5 more seconds
  await page.screenshot({ path: `${SHOTS}/05-quick-scan.png` });
  ok((await stock()) === 22, `quick scan with label held in view for 5s removed exactly 1 (stock ${await stock()})`);

  // Undo from quick scan session
  await page.getByRole("button", { name: "Undo" }).first().click();
  await page.waitForFunction(() => document.body.innerText.includes("undone"), null, { timeout: 10000 });
  ok((await stock()) === 23, "undo restored stock to 23");

  // Offline: action is queued, NOT applied, then synced exactly once on reconnect.
  await page.goto(`${APP}/scan/quick`);
  await page.waitForFunction(() => document.body.innerText.includes("→"), null, { timeout: 20000 });
  ok((await stock()) === 22, "quick scan (online) 23 → 22");
  await ctx.setOffline(true);
  await page.getByText("Offline — you can still scan").waitFor({ timeout: 5000 });
  await page.fill('input[aria-label="Manual barcode input"]', "6291041500213");
  await page.press('input[aria-label="Manual barcode input"]', "Enter");
  await page.getByText("1 pending sync").waitFor({ timeout: 10000 });
  ok((await stock()) === 22, "offline removal queued, stock untouched on server");
  await page.screenshot({ path: `${SHOTS}/05b-offline-queued.png` });
  await ctx.setOffline(false);
  await page.getByText(/Synced 1 offline action/).waitFor({ timeout: 15000 });
  ok((await stock()) === 21, "reconnect synced the queued removal once (22 → 21)");
  await page.waitForTimeout(1500);
  ok((await stock()) === 21, "no duplicate apply after sync");

  // Unknown barcode via manual input (employee cannot create)
  await page.goto(`${APP}/scan`);
  await page.fill('input[aria-label="Manual barcode input"]', "4006381333931");
  await page.getByRole("button", { name: "Look up" }).click().catch(async () => page.press('input[aria-label="Manual barcode input"]', "Enter"));
  await page.getByText("UNKNOWN BARCODE").waitFor({ timeout: 15000 });
  ok(await page.getByText("Ask a manager to create it").isVisible(), "employee sees UNKNOWN BARCODE without create button");
  await page.screenshot({ path: `${SHOTS}/06-unknown-employee.png` });

  // Employee cannot open admin pages
  await page.goto(`${APP}/users`);
  ok(await page.getByText("Not allowed").isVisible({ timeout: 10000 }), "employee blocked from Users page");

  // ------------------------------------------------------- admin flow -----
  await ctx.clearCookies();
  await page.evaluate(() => localStorage.clear());
  await login("nasr@example.com");
  await page.goto(`${APP}/products/new?barcode=4006381333931&format=ean_13`);
  ok(await page.locator('input[value="4006381333931"]').isDisabled(), "unknown barcode prefilled and locked");
  await page.getByPlaceholder("e.g. Samsung USB-C Cable 1m").fill("Battery AA");
  await page.locator("label:has-text('Current quantity') input").fill("12");
  await page.locator("label:has-text('Minimum stock') input").fill("5");
  await page.screenshot({ path: `${SHOTS}/07-create-product.png`, fullPage: true });
  await page.getByRole("button", { name: "Create product" }).click();
  await page.waitForURL(/\/products\/[0-9a-f-]{36}$/, { timeout: 15000 });
  const created = (await db.query("select current_stock, barcode_format from products where barcode = '4006381333931'")).rows[0];
  ok(created?.current_stock === 12 && created.barcode_format === "ean_13", "product created with initial stock 12");
  await page.screenshot({ path: `${SHOTS}/08-product-detail.png`, fullPage: true });

  // Duplicate barcode detection
  await page.goto(`${APP}/products/new?barcode=6291041500213&format=ean_13`);
  await page.getByText("This barcode already belongs to:").waitFor({ timeout: 10000 });
  ok(await page.getByText("SKU: CAB-001").isVisible(), "duplicate barcode shows existing product");
  ok(await page.getByRole("button", { name: "Create product" }).isDisabled(), "cannot create duplicate");
  await page.screenshot({ path: `${SHOTS}/09-duplicate.png` });

  // Desktop dashboard screenshot
  await page.setViewportSize({ width: 1440, height: 900 });
  const desk = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, storageState: await ctx.storageState() });
  const dp = await desk.newPage();
  await dp.goto(`${APP}/`); await dp.getByText("Inventory dashboard").waitFor(); await dp.waitForTimeout(800);
  await dp.screenshot({ path: `${SHOTS}/10-dashboard-desktop.png` });
  await dp.goto(`${APP}/products`); await dp.getByRole("link", { name: "Battery AA" }).waitFor(); await dp.screenshot({ path: `${SHOTS}/11-products-desktop.png` });
  await dp.goto(`${APP}/movements`); await dp.getByText("REMOVE").first().waitFor(); await dp.screenshot({ path: `${SHOTS}/12-movements-desktop.png` });
  await dp.goto(`${APP}/reports`); await dp.waitForTimeout(1200); await dp.screenshot({ path: `${SHOTS}/13-reports-desktop.png` });
  // ---- advanced features (admin) ----
  await dp.goto(`${APP}/`); await dp.getByText("Units in & out").waitFor();
  ok(await dp.locator("svg").filter({ has: dp.locator("path, rect") }).count() > 0, "dashboard renders movement charts");

  // Stock-take: start, count by typing, apply → adjustment recorded as source stock_count
  const before = await stock();
  await dp.goto(`${APP}/stock-takes`);
  await dp.getByRole("button", { name: "New stock-take" }).click();
  await dp.getByRole("button", { name: "Start stock-take" }).click();
  await dp.waitForURL(/\/stock-takes\/[0-9a-f-]{36}$/, { timeout: 15000 });
  const cnt = dp.locator('input[aria-label="Counted Samsung Cable"]');
  await cnt.fill(String(before - 2)); await cnt.press("Enter");
  await dp.getByText("-2", { exact: true }).waitFor({ timeout: 10000 });
  await dp.screenshot({ path: `${SHOTS}/14-stock-take.png` });
  dp.once("dialog", (d) => d.accept());
  await dp.getByRole("button", { name: /Apply differences/ }).click();
  await dp.getByText(/Applied: \d+ adjustments/).waitFor({ timeout: 15000 });
  const adj = (await db.query("select type, quantity, source, reference from stock_movements order by id desc limit 1")).rows[0];
  ok((await stock()) === before - 2 && adj.type === "adjust" && adj.source === "stock_count" && /^SC-/.test(adj.reference),
    `stock-take applied: ${before} → ${before - 2}, movement ${JSON.stringify(adj)}`);

  // Permissions matrix: admin revokes "Add stock" for employees
  await dp.goto(`${APP}/permissions`);
  const box = dp.locator('input[aria-label="Add stock employee"]');
  await box.waitFor(); ok(await box.isChecked(), "employees may add stock by default");
  await box.uncheck();
  await dp.getByRole("button", { name: /^Save/ }).click();
  await dp.getByText(/Saved 1 change/).waitFor({ timeout: 10000 });
  const rp = (await db.query("select allowed from role_permissions where role = 'employee' and permission = 'stock.add'")).rows[0];
  ok(rp.allowed === false, "permission change stored in the database");
  await dp.screenshot({ path: `${SHOTS}/15-permissions.png` });
  await db.query("update role_permissions set allowed = true where role = 'employee' and permission = 'stock.add'");

  // Restock recommendations & Excel page (Microsoft not configured in tests)
  await dp.goto(`${APP}/restock?tab=recommendations`);
  await dp.getByText(/Suggested quantity|Nothing to reorder/).first().waitFor({ timeout: 10000 });
  ok(true, "restock recommendations render");
  await dp.screenshot({ path: `${SHOTS}/16-recommendations.png` });
  await dp.goto(`${APP}/excel`);
  await dp.getByText("No workbook connected").waitFor({ timeout: 10000 });
  ok(await dp.getByRole("button", { name: "Create report workbook" }).isVisible(), "Excel page shows setup when no workbook is connected");
  await dp.screenshot({ path: `${SHOTS}/17-excel.png` });
  await dp.goto(`${APP}/backups`); await dp.getByText(/No backups yet|Back up now/).first().waitFor();
  ok(true, "backups page renders");

  // ---- P1: stores & accountability ----
  // Store B with 5 cables, added by the admin.
  const storeB = (await db.query("insert into locations (name, kind) values ('Store B', 'warehouse') returning id")).rows[0].id;
  const cableId = (await db.query("select id from products where sku = 'CAB-001'")).rows[0].id;
  await db.query(`begin; select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', true);
    select stock_add('${cableId}', 5, '${storeB}'); commit;`); // added by Nasr (admin)
  // Admin restricts Ahmed to Main Warehouse on the Users page.
  await dp.goto(`${APP}/users`);
  await dp.locator("li", { hasText: "ahmed@example.com" }).getByRole("button", { name: "Stores" }).click();
  await dp.locator('input[aria-label="All stores"]').uncheck();
  await dp.locator('input[aria-label="Store Main Warehouse"]').check();
  await dp.getByRole("button", { name: "Save" }).click();
  await dp.getByText("Store access saved").waitFor();
  const acc = (await db.query("select p.all_stores, array_agg(l.name) stores from profiles p join user_stores us on us.user_id = p.id join locations l on l.id = us.store_id where p.email = 'ahmed@example.com' group by 1")).rows[0];
  ok(acc && acc.all_stores === false && acc.stores.join() === "Main Warehouse", "admin restricts Ahmed to Main Warehouse (Users page)", acc);
  await dp.screenshot({ path: `${SHOTS}/18-users-stores.png` });

  // Ahmed on his phone (phone clock set to New York — the app must still show Oman time).
  const tech = await browser.newContext({ ...devices["iPhone 13"], timezoneId: "America/New_York" });
  const tp = await tech.newPage();
  await tp.goto(`${APP}/login`);
  await tp.fill('input[type="email"]', "ahmed@example.com"); await tp.fill('input[type="password"]', "test-password");
  await tp.click('button[type="submit"]'); await tp.waitForURL(`${APP}/`, { timeout: 15000 });
  ok(await tp.locator("header").getByText("Main Warehouse").waitFor({ timeout: 10000 }).then(() => true, () => false), "active store shown in the top bar");
  // 1 open app, 2 scan (manual entry = same path as camera), 3 REMOVE, 4 quantity, 5 confirm
  await tp.goto(`${APP}/scan`);
  await tp.fill('input[aria-label="Manual barcode input"]', "6291041500213");
  await tp.press('input[aria-label="Manual barcode input"]', "Enter");
  await tp.getByText("Other stores").waitFor({ timeout: 15000 });
  ok(await tp.getByText("Store B: 5").isVisible(), "scan card shows stock in other stores (Store B: 5)");
  await tp.screenshot({ path: `${SHOTS}/19-scan-store.png` });
  const techBefore = await stock();
  await tp.getByRole("button", { name: "REMOVE" }).click();
  await tp.getByRole("button", { name: "Increase" }).click();           // quantity 2
  await tp.screenshot({ path: `${SHOTS}/20-remove-store.png` });
  await tp.getByRole("button", { name: /CONFIRM −2/ }).click();
  await tp.getByText("Done").waitFor();
  const tmv = (await db.query(`select m.user_name, m.quantity, s.name store, m.created_at from stock_movements m
    left join locations s on s.id = m.from_store_id order by m.id desc limit 1`)).rows[0];
  ok((await stock()) === techBefore - 2 && tmv.user_name === "Ahmed" && tmv.store === "Main Warehouse",
    `remove recorded automatically: user ${tmv.user_name}, store ${tmv.store}, server time`);
  await tp.getByRole("button", { name: "OK" }).click();
  // Item page: last activity in Oman time
  await tp.goto(`${APP}/products/${cableId}`);
  const la = tp.getByTestId("last-activity");
  await la.getByText(/Last removed/i).waitFor();
  const omanTime = new Date(tmv.created_at).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: "Asia/Muscat" });
  const laText = await la.innerText();
  ok(/Last removed\s+Ahmed · −2 pcs · Main Warehouse/i.test(laText) && laText.includes(omanTime), `last removal shown with Oman time ${omanTime}`, laText);
  ok(/Last added\s+Nasr · \+5 pcs · Store B/i.test(laText), "last addition shown (user, qty, store)", laText);
  await la.scrollIntoViewIfNeeded();
  await tp.screenshot({ path: `${SHOTS}/21-last-activity.png`, fullPage: true });
  // Store B is view-only for Ahmed: switch is impossible and removing there is refused by the database.
  ok(await tp.locator('select[aria-label="Active store"]').count() === 0, "Ahmed has a single store: no store switch");
  await db.query("update products set location_id = $1 where id = $2", [storeB, cableId]); // make Store B the main location
  await tp.goto(`${APP}/scan`);
  await tp.fill('input[aria-label="Manual barcode input"]', "6291041500213");
  await tp.press('input[aria-label="Manual barcode input"]', "Enter");
  await tp.getByRole("button", { name: "ADD STOCK" }).click();
  await tp.getByRole("button", { name: /CONFIRM \+1/ }).click();
  await tp.getByText("Done").waitFor();
  const add = (await db.query("select s.name store from stock_movements m left join locations s on s.id = m.to_store_id order by m.id desc limit 1")).rows[0];
  ok(add.store === "Main Warehouse", "ADD goes to the technician's store even when the item's main location is in another store");
  await tech.close();
  await desk.close();
} catch (e) {
  failures++;
  console.log("FAIL: exception", e.message.split("\n").slice(0, 25).join("\n"));
  await page.screenshot({ path: `${SHOTS}/error.png` }).catch(() => {});
} finally {
  await browser.close();
  await db.end();
}
console.log(failures ? `\n${failures} E2E checks FAILED` : "\nALL E2E TESTS PASSED");
process.exit(failures ? 1 : 0);
