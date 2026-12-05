// Private photo storage + background indexing.
//
// All reads and writes of the "product-images" bucket happen here, with the
// service-role client, after the calling route has checked the user. The
// bucket has no browser policies; browsers only ever get short-lived signed
// URLs for photos they are allowed to see (signPaths()).
import { randomUUID } from "node:crypto";
import { normalizePhoto } from "./images.mjs";
import { embedImage, modelTag, toPgVector, VisionUnavailable } from "./embed.mjs";

export const BUCKET = "product-images";
export const SIGNED_URL_SECONDS = Math.min(3600, Math.max(60, Number(process.env.IMAGE_URL_TTL_SECONDS) || 600));
export const MAX_PHOTOS_PER_PRODUCT = 12;
const MAX_ATTEMPTS = 5;

async function put(db, path, buf) {
  const { error } = await db.storage.from(BUCKET).upload(path, buf, { contentType: "image/jpeg", upsert: false, cacheControl: "3600" });
  if (error) throw new Error(`Storage upload failed: ${error.message}`);
}

/**
 * Validates, cleans and stores one reference photo; indexing happens later.
 * @param {any} db
 * @param {{ productId: string, buffer: Buffer, userId: string, viewLabel?: string | null, source?: string }} opts
 */
export async function addProductPhoto(db, { productId, buffer, userId, viewLabel = null, source = "upload" }) {
  const { count } = await db.from("product_images").select("id", { count: "exact", head: true }).eq("product_id", productId);
  if ((count ?? 0) >= MAX_PHOTOS_PER_PRODUCT) {
    const e = new Error(`A product can have at most ${MAX_PHOTOS_PER_PRODUCT} photos. Delete one first.`);
    e.status = 409;
    throw e;
  }
  const photo = await normalizePhoto(buffer);
  const id = randomUUID();
  const path = `products/${productId}/${id}.jpg`;
  const thumbPath = `products/${productId}/${id}_t.jpg`;
  await put(db, path, photo.large);
  await put(db, thumbPath, photo.thumb);
  const { data: last } = await db.from("product_images").select("sort_order").eq("product_id", productId)
    .order("sort_order", { ascending: false }).limit(1).maybeSingle();
  const { data, error } = await db.from("product_images").insert({
    id, product_id: productId, path, thumb_path: thumbPath, width: photo.width, height: photo.height, bytes: photo.large.length,
    view_label: viewLabel ? String(viewLabel).slice(0, 40) : null, sort_order: (last?.sort_order ?? -1) + 1,
    source, status: "pending", created_by: userId,
  }).select("id, product_id, path, thumb_path, width, height, view_label, sort_order, status, created_at").single();
  if (error) {
    await db.storage.from(BUCKET).remove([path, thumbPath]);
    throw new Error(error.message);
  }
  return data;
}

/** Stores a photo a technician could not match (reviews/…); never indexed. */
export async function storeReviewPhoto(db, buffer) {
  const photo = await normalizePhoto(buffer);
  const id = randomUUID();
  const path = `reviews/${id}.jpg`;
  const thumbPath = `reviews/${id}_t.jpg`;
  await put(db, path, photo.large);
  await put(db, thumbPath, photo.thumb);
  return { path, thumbPath, large: photo.large };
}

/** Copies an identified review photo into the product's reference photos. */
export async function promoteReviewPhoto(db, { reviewPath, productId, userId }) {
  const { data, error } = await db.storage.from(BUCKET).download(reviewPath);
  if (error) throw new Error(`Could not read the request photo: ${error.message}`);
  return addProductPhoto(db, { productId, buffer: Buffer.from(await data.arrayBuffer()), userId, source: "review", viewLabel: "technician photo" });
}

/**
 * Signed, expiring URLs. `paths` must already be authorised by the caller.
 * @param {any} db
 * @param {string[]} paths
 * @returns {Promise<Record<string, string>>}
 */
export async function signPaths(db, paths) {
  if (!paths.length) return {};
  const { data, error } = await db.storage.from(BUCKET).createSignedUrls(paths, SIGNED_URL_SECONDS);
  if (error) throw new Error(error.message);
  /** @type {Record<string, string>} */
  const out = {};
  for (const r of data ?? []) if (r.signedUrl && !r.error) out[r.path] = r.signedUrl;
  return out;
}

/**
 * @typedef {{ limit?: number, ids?: string[] | null, log?: (m: string) => void }} IndexOpts
 */
/**
 * Computes embeddings for photos waiting in the queue. Safe to run from
 * several places at once (a row is claimed by bumping `attempts`).
 * @param {any} db
 * @param {IndexOpts} [opts]
 * @returns {Promise<{ indexed: number, failed: number, skipped?: string }>}
 */
export async function indexPending(db, { limit = 25, ids = null, log = () => {} } = {}) {
  const tag = modelTag();
  let q = db.from("product_images").select("id, product_id, path, thumb_path, attempts, source")
    .eq("status", "pending").lt("attempts", MAX_ATTEMPTS).order("created_at").limit(limit);
  if (ids) q = q.in("id", ids);
  const { data: rows, error } = await q;
  if (error) throw new Error(error.message);
  let indexed = 0, failed = 0;
  for (const row of rows ?? []) {
    const { data: claimed } = await db.from("product_images").update({ attempts: row.attempts + 1 })
      .eq("id", row.id).eq("attempts", row.attempts).eq("status", "pending").select("id");
    if (!claimed?.length) continue; // another worker has it
    try {
      const { data: file, error: dErr } = await db.storage.from(BUCKET).download(row.path);
      if (dErr) throw new Error(`download: ${dErr.message}`);
      let buf = Buffer.from(await file.arrayBuffer());
      const patch = {};
      if (row.thumb_path === row.path) {
        // Legacy photo from the old public bucket: re-encode (strips metadata),
        // make a thumbnail, move it under the product's folder.
        const photo = await normalizePhoto(buf);
        const id = randomUUID();
        patch.path = `products/${row.product_id}/${id}.jpg`;
        patch.thumb_path = `products/${row.product_id}/${id}_t.jpg`;
        await put(db, patch.path, photo.large);
        await put(db, patch.thumb_path, photo.thumb);
        Object.assign(patch, { width: photo.width, height: photo.height, bytes: photo.large.length });
        buf = photo.large;
      }
      const vec = await embedImage(buf);
      const { error: uErr } = await db.from("product_images").update({
        ...patch, embedding: toPgVector(vec), embedding_model: tag, status: "ready", error: null, processed_at: new Date().toISOString(),
      }).eq("id", row.id);
      if (uErr) throw new Error(uErr.message);
      if (patch.path) await db.from("image_trash").upsert({ path: row.path });
      indexed++;
    } catch (e) {
      if (e instanceof VisionUnavailable) {
        await db.from("product_images").update({ attempts: row.attempts }).eq("id", row.id);
        return { indexed, failed, skipped: e.message };
      }
      failed++;
      const last = row.attempts + 1 >= MAX_ATTEMPTS;
      await db.from("product_images").update({ error: String(e.message).slice(0, 300), status: last ? "failed" : "pending" }).eq("id", row.id);
      log(`photo ${row.id}: ${e.message}`);
    }
  }
  return { indexed, failed };
}

/** Marks photos indexed with an older model/configuration for re-indexing. */
export async function queueReindex(db) {
  const tag = modelTag();
  const { data, error } = await db.from("product_images").update({ status: "pending", attempts: 0 })
    .or(`embedding_model.is.null,embedding_model.neq.${tag}`).neq("status", "pending").select("id");
  if (error) throw new Error(error.message);
  return data?.length ?? 0;
}

/** Deletes files of removed photos and old resolved identification requests. */
export async function emptyTrash(db, { limit = 200, reviewRetentionDays = 90 } = {}) {
  const cutoff = new Date(Date.now() - reviewRetentionDays * 86400_000).toISOString();
  const { data: oldReviews } = await db.from("vision_reviews").select("id, photo_path, thumb_path")
    .neq("status", "open").lt("resolved_at", cutoff).limit(limit);
  for (const r of oldReviews ?? []) {
    await db.from("image_trash").upsert([{ path: r.photo_path }, { path: r.thumb_path }]);
    await db.from("vision_reviews").delete().eq("id", r.id);
  }
  const { data: rows } = await db.from("image_trash").select("path").order("queued_at").limit(limit);
  const paths = (rows ?? []).map((r) => r.path);
  if (!paths.length) return { removed: 0 };
  const { error } = await db.storage.from(BUCKET).remove(paths);
  if (error) throw new Error(error.message);
  await db.from("image_trash").delete().in("path", paths);
  return { removed: paths.length };
}
