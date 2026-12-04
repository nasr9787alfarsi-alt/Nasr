// Concurrency test: many clients hit the same product at the same time.
// Uses real parallel PostgreSQL connections (env PGHOST/PGPORT from run.sh).
import pg from "pg";
import { randomUUID } from "node:crypto";

const ADMIN = "00000000-0000-0000-0000-00000000000a";
const EMPLOYEE = "00000000-0000-0000-0000-00000000000c";
let failures = 0;
const ok = (cond, label) => { console.log(`${cond ? "PASS" : "FAIL"}: ${label}`); if (!cond) failures++; };

async function client(userId) {
  const c = new pg.Client({ database: "postgres", user: "postgres" });
  await c.connect();
  await c.query("select set_config('request.jwt.claim.sub', $1, false)", [userId]);
  await c.query("set role authenticated");
  return c;
}

const admin = await client(ADMIN);
const { rows } = await admin.query(
  `select (product_create(jsonb_build_object('name','Battery AA','barcode','96385074','barcode_format','ean_8','minimum_stock',5,
     'location_id', (select id from locations where name = 'Main Warehouse' and parent_id is null)), 40) -> 'product' ->> 'id') as id`);
// The employee is restricted to Main Warehouse by stores.sql: the race below runs with store checks on.
const productId = rows[0].id;
const stock = async () => (await admin.query("select current_stock from products where id=$1", [productId])).rows[0].current_stock;

// 1) 60 concurrent "remove 1" against stock 40 -> exactly 40 succeed, stock 0, never negative.
const N = 60;
const clients = await Promise.all(Array.from({ length: N }, () => client(EMPLOYEE)));
const results = await Promise.allSettled(clients.map((c) => c.query("select stock_remove($1, 1)", [productId])));
const okCount = results.filter((r) => r.status === "fulfilled").length;
const insufficient = results.filter((r) => r.status === "rejected" && r.reason.hint === "INSUFFICIENT_STOCK").length;
ok(okCount === 40, `60 parallel removes on 40 units: ${okCount} succeeded (want 40)`);
ok(insufficient === 20, `${insufficient} rejected with INSUFFICIENT_STOCK (want 20)`);
ok((await stock()) === 0, `final stock is ${await stock()} (want 0)`);

// 2) Same request id fired 25 times concurrently (double-tap / retry storm) -> one movement.
await admin.query("select stock_add($1, 100)", [productId]);
const req = randomUUID();
const dup = await Promise.allSettled(clients.slice(0, 25).map((c) => c.query("select stock_remove($1, 3, null, null, $2) as r", [productId, req])));
const applied = dup.filter((r) => r.status === "fulfilled" && r.value.rows[0].r.duplicate === false).length;
ok(dup.every((r) => r.status === "fulfilled"), "all 25 duplicate requests returned successfully");
ok(applied === 1, `exactly one applied (${applied})`);
ok((await stock()) === 97, `stock 100 - 3 = ${await stock()} (want 97)`);

// 3) Mixed concurrent adds/removes -> exact arithmetic.
const ops = clients.map((c, i) => (i % 3 === 0
  ? c.query("select stock_add($1, 2)", [productId])
  : c.query("select stock_remove($1, 1)", [productId])));
await Promise.all(ops);
const adds = clients.filter((_, i) => i % 3 === 0).length; // 20 adds of 2
const removes = N - adds;                                   // 40 removes of 1
ok((await stock()) === 97 + adds * 2 - removes, `mixed ops: stock ${await stock()} (want ${97 + adds * 2 - removes})`);

// 4) Ledger consistency.
const inv = await admin.query(`select
  (select current_stock from products where id=$1) as cur,
  (select coalesce(sum(delta),0) from stock_movements where product_id=$1)::int as ledger,
  (select coalesce(sum(quantity),0) from stock_levels where product_id=$1)::int as levels`, [productId]);
const r = inv.rows[0];
ok(r.cur === r.ledger && r.cur === r.levels, `stock=${r.cur} ledger=${r.ledger} levels=${r.levels} all equal`);

await Promise.all([...clients, admin].map((c) => c.end()));
console.log(failures ? `\n${failures} concurrency checks FAILED` : "\nALL CONCURRENCY TESTS PASSED");
process.exit(failures ? 1 : 0);
