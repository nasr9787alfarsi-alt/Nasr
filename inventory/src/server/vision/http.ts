import { json } from "@/server/guard";
import { MAX_UPLOAD_BYTES, PhotoError } from "./images.mjs";

/** Reads the "photo" field of a multipart request (size-checked before buffering). */
export async function readPhoto(req: Request): Promise<{ buffer: Buffer; form: FormData }> {
  const len = Number(req.headers.get("content-length") || 0);
  if (len > MAX_UPLOAD_BYTES + 64 * 1024) throw new PhotoError("Photo is too large (max 10 MB).", 413);
  let form: FormData;
  try {
    form = await req.formData();
  } catch {
    throw new PhotoError("Send the photo as multipart/form-data in the field \"photo\".");
  }
  const file = form.get("photo");
  if (!file || typeof file === "string") throw new PhotoError("No photo received.");
  if (file.size > MAX_UPLOAD_BYTES) throw new PhotoError("Photo is too large (max 10 MB).", 413);
  return { buffer: Buffer.from(await file.arrayBuffer()), form };
}

export function errorResponse(e: unknown) {
  const err = e as { status?: number; message?: string; name?: string };
  if (e instanceof PhotoError || (err.status && err.status < 500)) return json({ error: err.message }, err.status ?? 400);
  if (err.name === "VisionUnavailable" || /model not installed/i.test(err.message ?? "")) {
    return json({ error: "Image search is not set up on this server yet (model files missing).", code: "VISION_UNAVAILABLE" }, 503);
  }
  console.error("[vision]", e);
  return json({ error: "Something went wrong while processing the photo. Please try again." }, 500);
}

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export const isUuid = (s: unknown): s is string => typeof s === "string" && UUID.test(s);

// Simple per-user rate limit (single server process; enough for a small team).
const hits = new Map<string, number[]>();
export function rateLimited(key: string, max: number, windowMs = 60_000) {
  const now = Date.now();
  const list = (hits.get(key) ?? []).filter((t) => now - t < windowMs);
  if (list.length >= max) { hits.set(key, list); return true; }
  list.push(now);
  hits.set(key, list);
  if (hits.size > 5000) hits.clear();
  return false;
}
