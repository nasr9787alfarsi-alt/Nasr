// Microsoft identity: access tokens for Graph, server-side only.
//   app        — client credentials (Microsoft Entra app registration +
//                client secret kept in server env vars only). Recommended:
//                application permission Sites.Selected, granted on the one
//                SharePoint site that holds the workbook (MS_SHAREPOINT_SITE).
//   delegated  — an admin signs in once (OAuth code + PKCE); the refresh token
//                is stored AES-256-GCM encrypted in the database. Works with
//                personal OneDrive and business accounts.
//   static     — a pre-issued access token from the environment (diagnostics
//                and the live verification script only).
import crypto from "node:crypto";

const LOGIN = "https://login.microsoftonline.com";
export const DELEGATED_SCOPES = "offline_access openid profile User.Read Files.ReadWrite";

// ------------------------------------------------------------ encryption ---
function key() {
  const raw = process.env.EXCEL_TOKEN_ENCRYPTION_KEY ?? "";
  const buf = /^[0-9a-f]{64}$/i.test(raw) ? Buffer.from(raw, "hex") : Buffer.from(raw, "base64");
  if (buf.length !== 32) throw new Error("EXCEL_TOKEN_ENCRYPTION_KEY must be 32 bytes (64 hex chars or base64).");
  return buf;
}

export function encryptSecret(plain) {
  const iv = crypto.randomBytes(12);
  const c = crypto.createCipheriv("aes-256-gcm", key(), iv);
  const enc = Buffer.concat([c.update(plain, "utf8"), c.final()]);
  return `v1.${iv.toString("base64")}.${c.getAuthTag().toString("base64")}.${enc.toString("base64")}`;
}

export function decryptSecret(blob) {
  const [v, iv, tag, data] = String(blob).split(".");
  if (v !== "v1") throw new Error("Unknown secret format");
  const d = crypto.createDecipheriv("aes-256-gcm", key(), Buffer.from(iv, "base64"));
  d.setAuthTag(Buffer.from(tag, "base64"));
  return Buffer.concat([d.update(Buffer.from(data, "base64")), d.final()]).toString("utf8");
}

// ----------------------------------------------------------- token flows ---
export function authMode() {
  const m = process.env.MS_AUTH_MODE;
  if (m === "app" || m === "delegated" || m === "static") return m;
  if (process.env.MS_GRAPH_ACCESS_TOKEN) return "static";
  if (process.env.MS_CLIENT_SECRET && process.env.MS_TENANT_ID && (process.env.MS_DRIVE_ID || process.env.MS_SHAREPOINT_SITE)) return "app";
  return "delegated";
}

export function msConfigured() {
  const mode = authMode();
  if (mode === "static") return Boolean(process.env.MS_GRAPH_ACCESS_TOKEN);
  if (mode === "app") return Boolean(process.env.MS_TENANT_ID && process.env.MS_CLIENT_ID && process.env.MS_CLIENT_SECRET
    && (process.env.MS_DRIVE_ID || process.env.MS_SHAREPOINT_SITE));
  return Boolean(process.env.MS_CLIENT_ID && process.env.MS_CLIENT_SECRET && process.env.EXCEL_TOKEN_ENCRYPTION_KEY);
}

async function tokenRequest(tenant, params) {
  const res = await fetch(`${LOGIN}/${encodeURIComponent(tenant)}/oauth2/v2.0/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams(params),
  });
  const j = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(`Microsoft sign-in failed: ${j.error_description?.split("\r\n")[0] ?? j.error ?? res.status}`);
    err.code = j.error ?? "token_error";
    err.status = res.status;
    throw err;
  }
  return j;
}

/**
 * Returns an async getToken() with caching.
 * @param {{ loadRefreshToken?: () => Promise<string | null>, saveRefreshToken?: (t: string) => Promise<void> }} store
 */
export function createTokenProvider(store = {}) {
  const mode = authMode();
  let cached = null; // { token, exp }
  return async function getToken() {
    if (mode === "static") return process.env.MS_GRAPH_ACCESS_TOKEN;
    if (cached && cached.exp > Date.now() + 120000) return cached.token;
    let j;
    if (mode === "app") {
      j = await tokenRequest(process.env.MS_TENANT_ID, {
        client_id: process.env.MS_CLIENT_ID,
        client_secret: process.env.MS_CLIENT_SECRET,
        grant_type: "client_credentials",
        scope: "https://graph.microsoft.com/.default",
      });
    } else {
      const refresh = await store.loadRefreshToken?.();
      if (!refresh) {
        const e = new Error("Microsoft account not connected. An admin must click “Connect Microsoft account” on the Excel page.");
        e.code = "not_connected";
        throw e;
      }
      j = await tokenRequest(process.env.MS_TENANT_ID || "common", {
        client_id: process.env.MS_CLIENT_ID,
        client_secret: process.env.MS_CLIENT_SECRET,
        grant_type: "refresh_token",
        refresh_token: refresh,
        scope: DELEGATED_SCOPES,
      });
      if (j.refresh_token && j.refresh_token !== refresh) await store.saveRefreshToken?.(j.refresh_token);
    }
    cached = { token: j.access_token, exp: Date.now() + (Number(j.expires_in) || 3600) * 1000 };
    return cached.token;
  };
}

// ---------------------------------------------------- delegated sign-in ---
export function pkcePair() {
  const verifier = crypto.randomBytes(32).toString("base64url");
  const challenge = crypto.createHash("sha256").update(verifier).digest("base64url");
  return { verifier, challenge };
}

export function authorizeUrl({ redirectUri, state, challenge }) {
  const u = new URL(`${LOGIN}/${encodeURIComponent(process.env.MS_TENANT_ID || "common")}/oauth2/v2.0/authorize`);
  u.search = new URLSearchParams({
    client_id: process.env.MS_CLIENT_ID ?? "",
    response_type: "code",
    redirect_uri: redirectUri,
    response_mode: "query",
    scope: DELEGATED_SCOPES,
    state,
    code_challenge: challenge,
    code_challenge_method: "S256",
    prompt: "select_account",
  }).toString();
  return u.toString();
}

export async function exchangeCode({ code, redirectUri, verifier }) {
  return tokenRequest(process.env.MS_TENANT_ID || "common", {
    client_id: process.env.MS_CLIENT_ID,
    client_secret: process.env.MS_CLIENT_SECRET,
    grant_type: "authorization_code",
    code,
    redirect_uri: redirectUri,
    code_verifier: verifier,
    scope: DELEGATED_SCOPES,
  });
}
