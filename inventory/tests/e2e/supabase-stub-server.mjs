/**
 * Test-only stand-in for the Supabase HTTP API (auth + a PostgREST subset),
 * backed by a REAL PostgreSQL database with the project's migrations.
 * Every request runs as role `authenticated` with the caller's user id, so
 * RLS policies and the stock functions are exercised exactly as in production.
 *
 * Not for production use. Usage: PGHOST=... PGPORT=... node supabase-stub-server.mjs 54321
 */
import http from "node:http";
import pg from "pg";

const PORT = Number(process.argv[2] ?? 54321);
const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 10 });
const IDENT = /^[a-z_][a-z0-9_]*$/;

const send = (res, status, body, headers = {}) => {
  res.writeHead(status, { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*", "Access-Control-Expose-Headers": "Content-Range", ...headers });
  res.end(body === undefined ? "" : JSON.stringify(body));
};
const readBody = (req) => new Promise((r) => { let d = ""; req.on("data", (c) => (d += c)); req.on("end", () => r(d ? JSON.parse(d) : {})); });

const SERVICE = "service"; // userId sentinel for the service-role key

async function asUser(userId, fn) {
  const c = await pool.connect();
  try {
    await c.query("begin");
    if (userId === SERVICE) {
      await c.query("set local role service_role");
    } else if (userId) {
      await c.query("select set_config('request.jwt.claim.sub', $1, true)", [userId]);
      await c.query("set local role authenticated");
    } else await c.query("set local role anon");
    const r = await fn(c);
    await c.query("commit");
    return r;
  } catch (e) {
    await c.query("rollback").catch(() => {});
    throw e;
  } finally { c.release(); }
}

const pgErr = (res, e) => send(res, e.code === "42501" ? 403 : 400, { code: e.code, message: e.message, details: e.detail ?? null, hint: e.hint ?? null });

// tokens are "tok-<uuid>"
const userFromAuth = (req) => {
  if ((req.headers.authorization ?? "") === `Bearer ${process.env.STUB_SERVICE_KEY ?? "service-role-test-key"}`) return SERVICE;
  const m = /Bearer tok-([0-9a-f-]{36})/.exec(req.headers.authorization ?? "");
  return m ? m[1] : null;
};
const session = (u) => ({ access_token: `tok-${u.id}`, token_type: "bearer", expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600,
  refresh_token: `ref-${u.id}`, user: userJson(u) });
const userJson = (u) => ({ id: u.id, aud: "authenticated", role: "authenticated", email: u.email, user_metadata: u.raw_user_meta_data ?? {}, app_metadata: {}, created_at: u.created_at });

function parseFilter(col, raw, params) {
  if (!IDENT.test(col)) throw new Error("bad column");
  const i = raw.indexOf(".");
  const op = raw.slice(0, i), val = raw.slice(i + 1);
  const p = () => { params.push(val); return `$${params.length}`; };
  switch (op) {
    case "eq": return `${col} = ${p()}`;
    case "neq": return `${col} <> ${p()}`;
    case "gte": return `${col} >= ${p()}`;
    case "lt": return `${col} < ${p()}`;
    case "gt": return `${col} > ${p()}`;
    case "lte": return `${col} <= ${p()}`;
    case "ilike": params.push(val.replace(/\*/g, "%")); return `${col} ilike $${params.length}`;
    case "like": params.push(val.replace(/\*/g, "%")); return `${col} like $${params.length}`;
    case "is": return `${col} is ${val === "null" ? "null" : val === "true" ? "true" : "false"}`;
    case "in": { const list = val.replace(/^\(|\)$/g, "").split(",").map((s) => s.replace(/^"|"$/g, "")); params.push(list); return `${col}::text = any($${params.length})`; }
    case "not": { const [op2, ...rest] = val.split("."); return `not (${parseFilter(col, `${op2}.${rest.join(".")}`, params)})`; }
    default: throw new Error(`unsupported op ${op}`);
  }
}

http.createServer(async (req, res) => {
  if (req.method === "OPTIONS") return send(res, 204);
  const url = new URL(req.url, "http://x");
  try {
    // ------------------------------------------------------------ auth ----
    if (url.pathname === "/auth/v1/token") {
      const body = await readBody(req);
      const { rows } = await pool.query("select * from auth.users where lower(email) = lower($1) or ('ref-' || id) = $2", [body.email ?? "", body.refresh_token ?? ""]);
      if (!rows[0] || (body.password !== undefined && body.password !== "test-password")) return send(res, 400, { error: "invalid_grant", error_description: "Invalid login credentials", msg: "Invalid login credentials" });
      return send(res, 200, session(rows[0]));
    }
    if (url.pathname === "/auth/v1/user") {
      const id = userFromAuth(req);
      const { rows } = id ? await pool.query("select * from auth.users where id = $1", [id]) : { rows: [] };
      return rows[0] ? send(res, 200, userJson(rows[0])) : send(res, 401, { msg: "invalid JWT" });
    }
    if (url.pathname === "/auth/v1/logout") return send(res, 204);

    // ------------------------------------------------------------ rpc -----
    const userId = userFromAuth(req);
    let m = /^\/rest\/v1\/rpc\/([a-z_]+)$/.exec(url.pathname);
    if (m && req.method === "POST") {
      const fn = m[1], args = await readBody(req);
      const names = Object.keys(args).filter((k) => IDENT.test(k));
      const { rows: sigs } = await pool.query(
        `select proargnames as names, array(select format_type(t, null) from unnest(proargtypes) t) as types
           from pg_proc where proname = $1 and pronamespace = 'public'::regnamespace`, [fn]);
      const sig = sigs.find((s) => names.every((n) => (s.names ?? []).includes(n))) ?? { names: [], types: [] };
      const typeOf = (k) => sig.types[(sig.names ?? []).indexOf(k)];
      const params = names.map((k) => {
        const t = typeOf(k) ?? "";
        if (args[k] === null || args[k] === undefined) return null;
        if (t.endsWith("[]")) return args[k];
        return typeof args[k] === "object" ? JSON.stringify(args[k]) : args[k];
      });
      const call = `public.${fn}(${names.map((k, i) => `${k} => $${i + 1}${typeOf(k) ? `::${typeOf(k)}` : ""}`).join(", ")})`;
      const rows = await asUser(userId, async (c) => {
        const { rows: meta } = await c.query("select proretset from pg_proc where proname = $1 and pronamespace = 'public'::regnamespace limit 1", [fn]);
        if (meta[0]?.proretset) return (await c.query(`select coalesce(jsonb_agg(to_jsonb(t)), '[]'::jsonb) as r from ${call} t`, params)).rows[0].r;
        return (await c.query(`select to_jsonb(${call}) as r`, params)).rows[0].r;
      });
      return send(res, 200, rows);
    }

    // ------------------------------------------------------- tables -------
    m = /^\/rest\/v1\/([a-z_]+)$/.exec(url.pathname);
    if (m) {
      const table = m[1];
      const params = [];
      const where = [];
      let order = "", limit = "", offset = "";
      for (const [k, v] of url.searchParams) {
        if (k === "select" || k === "columns") continue;
        if (k === "order") { order = "order by " + v.split(",").map((o) => { const [c, dir] = o.split("."); if (!IDENT.test(c)) throw new Error("bad order"); return `${c} ${dir === "desc" ? "desc" : "asc"}`; }).join(", "); continue; }
        if (k === "limit") { limit = `limit ${parseInt(v, 10)}`; continue; }
        if (k === "offset") { offset = `offset ${parseInt(v, 10)}`; continue; }
        if (k === "or") {
          const parts = v.replace(/^\(|\)$/g, "").split(",").map((p) => { const [c, ...r] = p.split("."); return parseFilter(c, r.join("."), params); });
          where.push(`(${parts.join(" or ")})`); continue;
        }
        where.push(parseFilter(k, v, params));
      }
      const range = /(\d+)-(\d+)/.exec(req.headers["range"] ?? "");
      if (range) { offset = `offset ${range[1]}`; limit = `limit ${Number(range[2]) - Number(range[1]) + 1}`; }
      const w = where.length ? `where ${where.join(" and ")}` : "";
      const single = (req.headers.accept ?? "").includes("vnd.pgrst.object");
      const prefer = req.headers.prefer ?? "";

      if (req.method === "GET" || req.method === "HEAD") {
        const out = await asUser(userId, async (c) => {
          const rows = (await c.query(`select * from public.${table} ${w} ${order} ${limit} ${offset}`, params)).rows;
          const count = prefer.includes("count=exact") ? Number((await c.query(`select count(*) from public.${table} ${w}`, params)).rows[0].count) : null;
          return { rows, count };
        });
        const headers = out.count !== null ? { "Content-Range": `0-${Math.max(0, out.rows.length - 1)}/${out.count}` } : {};
        if (single) return out.rows.length === 1 ? send(res, 200, out.rows[0], headers) : send(res, 406, { code: "PGRST116", message: "JSON object requested, multiple (or no) rows returned", details: null, hint: null });
        return send(res, 200, out.rows, headers);
      }
      if (req.method === "POST" || req.method === "PATCH" || req.method === "DELETE") {
        const body = req.method === "DELETE" ? null : await readBody(req);
        const rows = await asUser(userId, async (c) => {
          if (req.method === "POST") {
            const list = Array.isArray(body) ? body : [body];
            const out = [];
            for (const row of list) {
              const cols = Object.keys(row).filter((k) => IDENT.test(k));
              const r = await c.query(`insert into public.${table} (${cols.join(",")}) values (${cols.map((_, i) => `$${i + 1}`).join(",")}) returning *`, cols.map((k) => row[k]));
              out.push(...r.rows);
            }
            return out;
          }
          if (req.method === "PATCH") {
            const cols = Object.keys(body).filter((k) => IDENT.test(k));
            const base = params.length;
            return (await c.query(`update public.${table} set ${cols.map((k, i) => `${k} = $${base + i + 1}`).join(", ")} ${w} returning *`, [...params, ...cols.map((k) => body[k])])).rows;
          }
          return (await c.query(`delete from public.${table} ${w} returning *`, params)).rows;
        });
        if (!prefer.includes("return=representation")) return send(res, 204);
        return single ? send(res, 200, rows[0]) : send(res, 200, rows);
      }
    }
    send(res, 404, { message: `not implemented: ${req.method} ${url.pathname}` });
  } catch (e) {
    if (e.code) return pgErr(res, e);
    send(res, 500, { message: String(e.message ?? e) });
  }
}).listen(PORT, () => console.log(`supabase stub on :${PORT}`));
