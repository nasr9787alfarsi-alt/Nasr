/**
 * TEST-ONLY MOCK of the Microsoft Graph endpoints used by the Excel sync.
 * It is NOT Microsoft Graph and proves nothing about compatibility with the
 * real service — that is what scripts/excel-verify-live.mjs is for. It lets
 * the automated tests exercise the sync engine deterministically, including
 * failure injection, simultaneous edits and disconnections.
 *
 * Emulated: file upload (xlsx parsed with exceljs, tables included),
 * SharePoint site / library lookup, workbook sessions, table range, header
 * row and column reads, worksheet range PATCH (values /
 * formulas), range clear / delete (shift up), table rows/add, subscriptions.
 * Control API under /__mock/* simulates people typing in Excel.
 */
import http from "node:http";
import crypto from "node:crypto";
import ExcelJS from "exceljs";
import { STATUS_FORMULA, statusText, INV } from "../../src/server/excel/layout.mjs";

const books = new Map(); // itemId -> { name, driveId, sheets: Map<name, Map<"r:c", {v,f}>>, tables: Map }
const failures = [];     // { count, status, method, pathIncludes, code }
const counters = { requests: 0, writes: 0, byKind: {} };
let latencyMs = 0;

const colIndex = (L) => [...L].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0) - 1;
const colLetter = (i) => { let s = "", n = i + 1; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
function parseRange(a) {
  const m = /^\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$/.exec(a);
  if (!m) throw Object.assign(new Error(`bad address ${a}`), { status: 400 });
  const r = { c1: colIndex(m[1]), r1: Number(m[2]), c2: colIndex(m[3] ?? m[1]), r2: Number(m[4] ?? m[2]) };
  return r;
}
const quoteSheet = (s) => (/^[A-Za-z0-9_]+$/.test(s) ? s : `'${s.replace(/'/g, "''")}'`);

function send(res, status, body) {
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(body === undefined ? "" : JSON.stringify(body));
}
const gerr = (res, status, code, message) => send(res, status, { error: { code, message } });
const readBody = (req) => new Promise((r) => { const parts = []; req.on("data", (c) => parts.push(c)); req.on("end", () => r(Buffer.concat(parts))); });

// ----------------------------------------------------------- workbook ----
async function loadXlsx(buf) {
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.load(buf);
  const sheets = new Map();
  const tables = new Map();
  wb.eachSheet((ws) => {
    const grid = new Map();
    ws.eachRow({ includeEmpty: false }, (row, r) => {
      row.eachCell({ includeEmpty: false }, (cell, c) => {
        const v = cell.value;
        if (v && typeof v === "object" && "formula" in v) grid.set(`${r}:${c - 1}`, { f: `=${v.formula}`, v: v.result ?? null });
        else if (v && typeof v === "object" && "richText" in v) grid.set(`${r}:${c - 1}`, { v: v.richText.map((x) => x.text).join("") });
        else if (v instanceof Date) grid.set(`${r}:${c - 1}`, { v: v.getTime() / 86400000 + 25569 });
        else if (v !== null && v !== undefined) grid.set(`${r}:${c - 1}`, { v });
      });
    });
    sheets.set(ws.name, grid);
    for (const t of ws.getTables()) {
      const model = t.table ?? t;
      const ref = parseRange(model.tableRef ?? model.ref);
      tables.set(model.name, { sheet: ws.name, startRow: ref.r1, startCol: ref.c1, width: ref.c2 - ref.c1 + 1, rows: ref.r2 - ref.r1 });
    }
  });
  return { sheets, tables };
}

function cellValue(book, sheet, r, c) {
  const cell = book.sheets.get(sheet)?.get(`${r}:${c}`);
  if (!cell) return "";
  if (cell.f) return evaluate(book, sheet, r, cell.f);
  return cell.v ?? "";
}

// Only the formulas the sync writes are evaluated (Stock Status).
function evaluate(book, sheet, r, f) {
  if (f === STATUS_FORMULA) {
    const t = [...book.tables.values()].find((x) => x.sheet === sheet && r > x.startRow && r <= x.startRow + x.rows);
    if (!t) return "#REF!";
    const headers = Array.from({ length: t.width }, (_, i) => String(cellValue(book, sheet, t.startRow, t.startCol + i)));
    const get = (name) => Number(cellValue(book, sheet, r, t.startCol + headers.indexOf(name))) || 0;
    return statusText(get(INV.quantity), get(INV.minimum), get(INV.critical));
  }
  return 0;
}

function setCell(book, sheet, r, c, input, asFormula) {
  const grid = book.sheets.get(sheet);
  if (!grid) throw Object.assign(new Error(`no sheet ${sheet}`), { status: 404, code: "ItemNotFound" });
  if (input === null || input === undefined || input === "") { grid.delete(`${r}:${c}`); return; }
  if (typeof input === "string" && input.startsWith("=") && asFormula !== false) grid.set(`${r}:${c}`, { f: input, v: null });
  else if (typeof input === "string" && input.startsWith("'")) grid.set(`${r}:${c}`, { v: input.slice(1) });
  else grid.set(`${r}:${c}`, { v: input });
}

function tableValues(book, t) {
  const out = [];
  for (let r = t.startRow; r <= t.startRow + t.rows; r++) {
    out.push(Array.from({ length: t.width }, (_, i) => cellValue(book, t.sheet, r, t.startCol + i)));
  }
  return out;
}

/** Insert `n` empty rows at sheet row `at` for columns [c1, c2] (cells below move down). */
function shiftDown(book, sheet, at, n, c1, c2) {
  const grid = book.sheets.get(sheet);
  const moved = [];
  for (const [k, v] of grid) {
    const [r, c] = k.split(":").map(Number);
    if (r >= at && c >= c1 && c <= c2) { moved.push([r, c, v]); grid.delete(k); }
  }
  for (const [r, c, v] of moved) grid.set(`${r + n}:${c}`, v);
  for (const t of book.tables.values()) {
    if (t.sheet !== sheet) continue;
    if (at <= t.startRow) t.startRow += n;
  }
}

function shiftUp(book, sheet, r1, r2, c1, c2) {
  const grid = book.sheets.get(sheet);
  const n = r2 - r1 + 1;
  const moved = [];
  for (const [k, v] of grid) {
    const [r, c] = k.split(":").map(Number);
    if (c < c1 || c > c2) continue;
    if (r >= r1 && r <= r2) grid.delete(k);
    else if (r > r2) { moved.push([r, c, v]); grid.delete(k); }
  }
  for (const [r, c, v] of moved) grid.set(`${r - n}:${c}`, v);
  for (const t of book.tables.values()) {
    if (t.sheet !== sheet) continue;
    const covers = c1 <= t.startCol && c2 >= t.startCol + t.width - 1;
    if (covers && r1 > t.startRow && r2 <= t.startRow + t.rows) t.rows = Math.max(1, t.rows - n);
  }
}

function addTableRows(book, t, values) {
  const at = t.startRow + t.rows + 1;
  shiftDown(book, t.sheet, at, values.length, t.startCol, t.startCol + t.width - 1);
  values.forEach((row, i) => row.forEach((v, j) => setCell(book, t.sheet, at + i, t.startCol + j, v)));
  t.rows += values.length;
}

// -------------------------------------------------------------- server ---
function takeFailure(method, path) {
  const f = failures.find((x) => x.count > 0 && (!x.method || x.method === method) && (!x.pathIncludes || path.includes(x.pathIncludes)));
  if (!f) return null;
  f.count--;
  return f;
}

export function startGraphMock(port = 0) {
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url, "http://x");
    const path = decodeURIComponent(url.pathname);
    try {
      // ---------------------------------------------------- control API --
      if (path.startsWith("/__mock/")) {
        const body = JSON.parse((await readBody(req)).toString() || "{}");
        const book = body.item ? books.get(body.item) : [...books.values()].at(-1);
        switch (path) {
          case "/__mock/reset": books.clear(); failures.length = 0; latencyMs = 0; Object.assign(counters, { requests: 0, writes: 0, byKind: {} }); return send(res, 200, {});
          case "/__mock/fail": failures.push({ ...body }); return send(res, 200, {});
          case "/__mock/clear-failures": failures.length = 0; return send(res, 200, {});
          case "/__mock/latency": latencyMs = body.ms ?? 0; return send(res, 200, {});
          case "/__mock/counters": return send(res, 200, counters);
          case "/__mock/state": {
            const out = {};
            for (const [name, t] of book.tables) {
              const v = tableValues(book, t);
              out[name] = { sheet: t.sheet, startRow: t.startRow, headers: v[0], rows: v.slice(1).map((r) => Object.fromEntries(v[0].map((h, i) => [h, r[i]]))) };
            }
            const cell = (s, a) => { const p = parseRange(a); return cellValue(book, s, p.r1, p.c1); };
            return send(res, 200, { tables: out, lists: Array.from({ length: 6 }, (_, c) => cell("Lists", `${colLetter(c)}2`)), dashboardC15: cell("Dashboard", "C15") });
          }
          case "/__mock/type": { // a person types a row at the bottom of a table
            const t = book.tables.get(body.table);
            const headers = tableValues(book, t)[0];
            const row = headers.map((h) => body.values[h] ?? "");
            const last = tableValues(book, t).at(-1);
            const lastEmpty = t.rows >= 1 && last.every((x) => x === "" || x === null);
            if (lastEmpty) row.forEach((v, j) => setCell(book, t.sheet, t.startRow + t.rows, t.startCol + j, v, false));
            else addTableRows(book, t, [row.map((v) => (typeof v === "string" && v.startsWith("=") ? `'${v}` : v))]);
            return send(res, 200, { row: t.startRow + t.rows });
          }
          case "/__mock/edit": { // a person edits cells of a table row: { table, match: {header: value}, set: {header: value} }
            const t = book.tables.get(body.table);
            const v = tableValues(book, t);
            const headers = v[0];
            const idx = v.slice(1).findIndex((r) => Object.entries(body.match).every(([h, x]) => String(r[headers.indexOf(h)]) === String(x)));
            if (idx < 0) return send(res, 404, { error: "row not found" });
            for (const [h, x] of Object.entries(body.set)) setCell(book, t.sheet, t.startRow + 1 + idx, t.startCol + headers.indexOf(h), x, false);
            return send(res, 200, { row: t.startRow + 1 + idx });
          }
          case "/__mock/insert-row": { // a person inserts an empty table row at data index `index`
            const t = book.tables.get(body.table);
            shiftDown(book, t.sheet, t.startRow + 1 + body.index, 1, t.startCol, t.startCol + t.width - 1);
            t.rows += 1;
            return send(res, 200, {});
          }
          case "/__mock/delete-row": {
            const t = book.tables.get(body.table);
            const r = t.startRow + 1 + body.index;
            shiftUp(book, t.sheet, r, r, t.startCol, t.startCol + t.width - 1);
            return send(res, 200, {});
          }
          case "/__mock/sort": { // a person sorts a table by a column (descending)
            const t = book.tables.get(body.table);
            const v = tableValues(book, t);
            const ci = v[0].indexOf(body.column);
            const grid = book.sheets.get(t.sheet);
            const rows = v.slice(1).map((_, i) => Array.from({ length: t.width }, (_, j) => grid.get(`${t.startRow + 1 + i}:${t.startCol + j}`)));
            const keyed = rows.map((cells, i) => ({ cells, k: String(v[i + 1][ci]) }));
            keyed.sort((a, b) => (a.k < b.k ? 1 : a.k > b.k ? -1 : 0));
            keyed.forEach(({ cells }, i) => cells.forEach((cell, j) => {
              const key = `${t.startRow + 1 + i}:${t.startCol + j}`;
              if (cell) grid.set(key, cell); else grid.delete(key);
            }));
            return send(res, 200, {});
          }
        }
        return send(res, 404, {});
      }

      // ------------------------------------------------------- Graph API --
      counters.requests++;
      if (latencyMs) await new Promise((r) => setTimeout(r, latencyMs));
      const auth = req.headers.authorization ?? "";
      if (!auth.startsWith("Bearer ") || auth === "Bearer ") return gerr(res, 401, "InvalidAuthenticationToken", "Access token is empty.");
      if (auth === "Bearer expired") return gerr(res, 401, "InvalidAuthenticationToken", "Lifetime validation failed, the token is expired.");
      if (auth === "Bearer invalid-token") return gerr(res, 401, "InvalidAuthenticationToken", "IDX14100: JWT is not well formed.");
      const f = takeFailure(req.method, path);
      if (f) {
        if (f.afterApply) { /* fall through, fail after doing the work */ } else {
          res.writeHead(f.status ?? 503, { "Content-Type": "application/json", ...(f.retryAfter ? { "Retry-After": String(f.retryAfter) } : {}) });
          return res.end(JSON.stringify({ error: { code: f.code ?? "serviceNotAvailable", message: "Injected failure (mock)" } }));
        }
      }
      const reply = (status, body) => {
        if (f?.afterApply) return gerr(res, f.status ?? 504, "gatewayTimeout", "Injected failure after applying (mock)");
        return send(res, status, body);
      };
      const raw = await readBody(req);
      const json = () => (raw.length ? JSON.parse(raw.toString()) : {});

      if (req.method === "GET" && path === "/me") return reply(200, { userPrincipalName: "mock.user@contoso.test", displayName: "Mock User" });
      if (req.method === "GET" && path === "/me/drive") return reply(200, { id: "mock-drive", driveType: "business" });

      let m = /^(?:\/me\/drive|\/drives\/([^/]+))\/root:\/(.+):\/content$/.exec(path);
      if (m && req.method === "PUT") {
        const id = "item-" + crypto.randomUUID().slice(0, 8);
        const { sheets, tables } = await loadXlsx(raw);
        const name = m[2].split("/").at(-1);
        books.set(id, { name, driveId: m[1] ?? "mock-drive", sheets, tables });
        return reply(201, { id, name, webUrl: `https://mock.sharepoint.test/${encodeURIComponent(m[2])}`, parentReference: { driveId: m[1] ?? "mock-drive" } });
      }

      // SharePoint site → document libraries (Sites.Selected flow)
      m = /^\/sites\/([^/:]+):(\/.*)$/.exec(path);
      if (m && req.method === "GET") {
        if (!m[1].endsWith(".sharepoint.com")) return gerr(res, 404, "itemNotFound", "Site not found");
        return reply(200, { id: `${m[1]},site-guid,web-guid`, name: m[2].split("/").at(-1), displayName: m[2].split("/").at(-1) });
      }
      m = /^\/sites\/([^/]+)\/(drive|drives)$/.exec(path);
      if (m && req.method === "GET") {
        const lib = { id: "mock-drive-docs", name: "Documents", driveType: "documentLibrary" };
        return reply(200, m[2] === "drive" ? lib : { value: [lib, { id: "mock-drive-stores", name: "Stores Reports", driveType: "documentLibrary" }] });
      }

      if (path.startsWith("/subscriptions")) {
        if (req.method === "POST") { const b = json(); return reply(201, { id: "sub-" + crypto.randomUUID().slice(0, 8), resource: b.resource, expirationDateTime: b.expirationDateTime }); }
        if (req.method === "PATCH") return reply(200, { id: path.split("/")[2], expirationDateTime: json().expirationDateTime });
        if (req.method === "DELETE") return reply(204);
      }

      m = /^\/drives\/([^/]+)\/items\/([^/]+)\/workbook\/(.*)$/.exec(path);
      if (!m) return gerr(res, 404, "itemNotFound", `Not found: ${path}`);
      const book = books.get(m[2]);
      if (!book) return gerr(res, 404, "itemNotFound", "The resource could not be found.");
      const rest = m[3];
      counters.byKind[req.method] = (counters.byKind[req.method] ?? 0) + 1;

      if (rest === "createSession" && req.method === "POST") return reply(201, { id: "sess-" + crypto.randomUUID(), persistChanges: true });
      if (rest === "closeSession" && req.method === "POST") return reply(204);

      m = /^tables\/([^/]+)\/range$/.exec(rest);
      if (m && req.method === "GET") {
        const t = book.tables.get(m[1]);
        if (!t) return gerr(res, 404, "ItemNotFound", `Table ${m[1]} not found`);
        const addr = `${quoteSheet(t.sheet)}!${colLetter(t.startCol)}${t.startRow}:${colLetter(t.startCol + t.width - 1)}${t.startRow + t.rows}`;
        return reply(200, { address: addr, values: tableValues(book, t) });
      }
      m = /^tables\/([^/]+)\/headerRowRange$/.exec(rest);
      if (m && req.method === "GET") {
        const t = book.tables.get(m[1]);
        if (!t) return gerr(res, 404, "ItemNotFound", `Table ${m[1]} not found`);
        const addr = `${quoteSheet(t.sheet)}!${colLetter(t.startCol)}${t.startRow}:${colLetter(t.startCol + t.width - 1)}${t.startRow}`;
        return reply(200, { address: addr, values: [tableValues(book, t)[0]] });
      }
      m = /^tables\/([^/]+)\/columns\/([^/]+)\/range$/.exec(rest);
      if (m && req.method === "GET") {
        const t = book.tables.get(m[1]);
        if (!t) return gerr(res, 404, "ItemNotFound", `Table ${m[1]} not found`);
        const v = tableValues(book, t);
        const ci = v[0].indexOf(m[2]);
        if (ci < 0) return gerr(res, 404, "ItemNotFound", `Column ${m[2]} not found`);
        const L = colLetter(t.startCol + ci);
        return reply(200, { address: `${quoteSheet(t.sheet)}!${L}${t.startRow}:${L}${t.startRow + t.rows}`, values: v.map((r) => [r[ci]]) });
      }
      m = /^tables\/([^/]+)\/rows\/add$/.exec(rest);
      if (m && req.method === "POST") {
        const t = book.tables.get(m[1]);
        const { values } = json();
        if (!Array.isArray(values) || values.some((r) => r.length !== t.width)) return gerr(res, 400, "InvalidArgument", "The number of columns does not match the table.");
        counters.writes++;
        addTableRows(book, t, values);
        return reply(201, { index: t.rows - 1, values });
      }
      m = /^worksheets\/([^/]+)\/range\(address='([^']+)'\)(\/clear|\/delete)?$/.exec(rest);
      if (m) {
        const sheet = m[1];
        if (!book.sheets.has(sheet)) return gerr(res, 404, "ItemNotFound", `Worksheet ${sheet} not found`);
        const a = parseRange(m[2]);
        if (req.method === "PATCH" && !m[3]) {
          const b = json();
          const data = b.formulas ?? b.values;
          const rows = a.r2 - a.r1 + 1, cols = a.c2 - a.c1 + 1;
          if (!Array.isArray(data) || data.length !== rows || data.some((r) => r.length !== cols)) {
            return gerr(res, 400, "InvalidArgument", "The number of rows or columns in the input array doesn't match the size or dimensions of the range.");
          }
          counters.writes++;
          data.forEach((row, i) => row.forEach((v, j) => setCell(book, sheet, a.r1 + i, a.c1 + j, v)));
          return reply(200, { address: `${quoteSheet(sheet)}!${m[2]}` });
        }
        if (req.method === "POST" && m[3] === "/clear") {
          counters.writes++;
          for (let r = a.r1; r <= a.r2; r++) for (let c = a.c1; c <= a.c2; c++) book.sheets.get(sheet).delete(`${r}:${c}`);
          return reply(204);
        }
        if (req.method === "POST" && m[3] === "/delete") {
          counters.writes++;
          shiftUp(book, sheet, a.r1, a.r2, a.c1, a.c2);
          return reply(204);
        }
      }
      return gerr(res, 400, "BadRequest", `Unsupported in mock: ${req.method} ${rest}`);
    } catch (e) {
      return gerr(res, e.status ?? 500, e.code ?? "InternalServerError", String(e.message ?? e));
    }
  });
  return new Promise((resolve) => server.listen(port, "127.0.0.1", () => resolve({ server, port: server.address().port })));
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const { port } = await startGraphMock(Number(process.argv[2] ?? 0));
  console.log(`graph mock on :${port}`);
}
