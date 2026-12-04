// Minimal Microsoft Graph client for the Excel workbook REST API.
// - retries throttling / transient failures (429, 502, 503, 504, network) with
//   exponential backoff and Retry-After
// - never retries non-idempotent requests after the server may have applied
//   them, EXCEPT where the caller marks them safe (the sync engine's writes
//   are idempotent by design: they set absolute cell values)
// - workbook sessions (persistChanges) for lower latency and consistency

export class GraphError extends Error {
  constructor(status, code, message, { retryable = false, retryAfter = null, path = "" } = {}) {
    super(`Graph ${status} ${code}: ${message}${path ? ` (${path})` : ""}`);
    this.name = "GraphError";
    this.status = status;
    this.code = code;
    this.retryable = retryable;
    this.retryAfter = retryAfter;
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const RETRY_STATUS = new Set([429, 500, 502, 503, 504]);

export class GraphClient {
  /**
   * @param {{ baseUrl?: string, getToken: () => Promise<string>, fetch?: typeof fetch, maxRetries?: number, timeoutMs?: number, log?: (msg: string) => void }} opts
   */
  constructor(opts) {
    this.baseUrl = (opts.baseUrl ?? "https://graph.microsoft.com/v1.0").replace(/\/$/, "");
    this.getToken = opts.getToken;
    this.fetch = opts.fetch ?? globalThis.fetch.bind(globalThis);
    this.maxRetries = opts.maxRetries ?? 4;
    this.timeoutMs = opts.timeoutMs ?? 30000;
    this.log = opts.log ?? (() => {});
    this.requests = 0;
  }

  /**
   * @param {string} method
   * @param {string} path  path relative to baseUrl (starting with /) or absolute URL
   * @param {{ body?: unknown, raw?: Uint8Array | Buffer, contentType?: string, sessionId?: string | null, headers?: Record<string,string>, retry?: boolean }} [opts]
   */
  async request(method, path, opts = {}) {
    const url = path.startsWith("http") ? path : this.baseUrl + path;
    const retry = opts.retry ?? true;
    for (let attempt = 0; ; attempt++) {
      const headers = { Authorization: `Bearer ${await this.getToken()}`, ...(opts.headers ?? {}) };
      if (opts.sessionId) headers["workbook-session-id"] = opts.sessionId;
      let body;
      if (opts.raw) { body = opts.raw; headers["Content-Type"] = opts.contentType ?? "application/octet-stream"; }
      else if (opts.body !== undefined) { body = JSON.stringify(opts.body); headers["Content-Type"] = "application/json"; }

      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), this.timeoutMs);
      let res;
      try {
        this.requests++;
        res = await this.fetch(url, { method, headers, body, signal: ctrl.signal });
      } catch (e) {
        clearTimeout(timer);
        const err = new GraphError(0, "network", e?.name === "AbortError" ? "request timed out" : String(e?.message ?? e), { retryable: true, path });
        if (retry && attempt < this.maxRetries) { await this.backoff(attempt, null, err); continue; }
        throw err;
      }
      clearTimeout(timer);

      if (res.ok) {
        if (res.status === 204) return null;
        const ct = res.headers.get("content-type") ?? "";
        if (ct.includes("application/json")) return res.json();
        return Buffer.from(await res.arrayBuffer());
      }

      let code = "error", message = res.statusText;
      try {
        const j = await res.json();
        code = j?.error?.code ?? code;
        message = j?.error?.message ?? message;
      } catch { /* not JSON */ }
      const retryAfter = Number(res.headers.get("retry-after")) || null;
      const err = new GraphError(res.status, code, message, { retryable: RETRY_STATUS.has(res.status), retryAfter, path });
      if (retry && err.retryable && attempt < this.maxRetries) { await this.backoff(attempt, retryAfter, err); continue; }
      throw err;
    }
  }

  async backoff(attempt, retryAfter, err) {
    const ms = retryAfter ? Math.min(retryAfter * 1000, 60000) : Math.min(500 * 2 ** attempt + Math.random() * 250, 15000);
    this.log(`graph retry ${attempt + 1} in ${Math.round(ms)}ms: ${err.message}`);
    await sleep(ms);
  }

  get(path, o) { return this.request("GET", path, o); }
  post(path, body, o) { return this.request("POST", path, { ...o, body }); }
  patch(path, body, o) { return this.request("PATCH", path, { ...o, body }); }
  delete(path, o) { return this.request("DELETE", path, o); }
}

const q = (s) => encodeURIComponent(s).replace(/'/g, "''");

/** Workbook helper bound to one drive item, with an optional session. */
export class Workbook {
  /** @param {GraphClient} graph @param {{ driveId: string, itemId: string }} ref */
  constructor(graph, ref) {
    this.graph = graph;
    this.base = `/drives/${encodeURIComponent(ref.driveId)}/items/${encodeURIComponent(ref.itemId)}/workbook`;
    this.sessionId = null;
  }

  async openSession() {
    try {
      const s = await this.graph.post(`${this.base}/createSession`, { persistChanges: true });
      this.sessionId = s?.id ?? null;
    } catch (e) {
      // Sessionless mode still works (each request is persisted on its own).
      if (e instanceof GraphError && (e.status === 401 || e.status === 403 || e.status === 404)) throw e;
      this.sessionId = null;
    }
  }

  async closeSession() {
    if (!this.sessionId) return;
    const id = this.sessionId;
    this.sessionId = null;
    await this.graph.post(`${this.base}/closeSession`, {}, { sessionId: id, retry: false }).catch(() => {});
  }

  opts(extra) { return { sessionId: this.sessionId, ...extra }; }

  /** Returns { sheet, startRow, startCol, values } — values includes the header row. */
  async readTable(table) {
    const r = await this.graph.get(`${this.base}/tables/${q(table)}/range?$select=address,values`, this.opts());
    const { sheet, startRow, startCol } = parseAddress(r.address);
    return { sheet, startRow, startCol, values: r.values ?? [] };
  }

  /** Writes a rectangular block. values/formulas: 2D array. */
  async writeRange(sheet, address, { values, formulas }) {
    const body = formulas ? { formulas } : { values };
    return this.graph.patch(`${this.base}/worksheets/${q(sheet)}/range(address='${address}')?$select=address`, body, this.opts());
  }

  async clearRange(sheet, address) {
    return this.graph.post(`${this.base}/worksheets/${q(sheet)}/range(address='${address}')/clear`, { applyTo: "Contents" }, this.opts());
  }

  async deleteRange(sheet, address) {
    return this.graph.post(`${this.base}/worksheets/${q(sheet)}/range(address='${address}')/delete`, { shift: "Up" }, this.opts());
  }

  /** Header row of a table: { sheet, startRow, startCol, width, headers }. */
  async readHeader(table) {
    const r = await this.graph.get(`${this.base}/tables/${q(table)}/headerRowRange?$select=address,values`, this.opts());
    const { sheet, startRow, startCol } = parseAddress(r.address);
    const headers = (r.values?.[0] ?? []).map((h) => String(h ?? "").trim());
    return { sheet, startRow, startCol, width: headers.length, headers };
  }

  /** One column of a table, header included: values is a 1-D array. */
  async readColumn(table, column) {
    const r = await this.graph.get(`${this.base}/tables/${q(table)}/columns/${q(column)}/range?$select=address,values`, this.opts());
    return (r.values ?? []).map((row) => row[0]);
  }

  /**
   * Appending is NOT idempotent: after a timeout Excel may already have added
   * the rows, so it is never retried here. The sync compares Movement IDs /
   * Product IDs at the next cycle and repairs instead (no duplicates).
   */
  async addRows(table, values) {
    return this.graph.post(`${this.base}/tables/${q(table)}/rows/add`, { index: null, values }, this.opts({ retry: false }));
  }
}

/** "'Stock Transactions'!A1:K12" -> { sheet, startRow: 1, startCol: 0 } */
export function parseAddress(address) {
  const m = /^(?:'((?:[^']|'')+)'|([^!]+))!\$?([A-Z]+)\$?(\d+)/.exec(address ?? "");
  if (!m) throw new Error(`Unexpected range address: ${address}`);
  const sheet = (m[1] ?? m[2]).replace(/''/g, "'");
  return { sheet, startRow: Number(m[4]), startCol: colIndex(m[3]) };
}

export function colIndex(letters) {
  let n = 0;
  for (const ch of letters) n = n * 26 + (ch.charCodeAt(0) - 64);
  return n - 1;
}

export function colLetter(i) {
  let s = "", n = i + 1;
  while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); }
  return s;
}
