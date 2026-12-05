import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { storeReviewPhoto } from "@/server/vision/store.mjs";
import { errorResponse, isUuid, rateLimited, readPhoto } from "@/server/vision/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** "I could not find it": send the photo (+ note) for a product editor to identify. */
export async function POST(req: Request) {
  const g = await requirePermission(req, null);
  if ("error" in g) return g.error;
  if (rateLimited(`review:${g.user.id}`, 10)) return json({ error: "Too many requests. Wait a minute." }, 429);
  try {
    const { buffer, form } = await readPhoto(req);
    const note = String(form.get("note") ?? "").trim().slice(0, 500) || null;
    let candidates: unknown[] = [];
    try { candidates = JSON.parse(String(form.get("candidates") ?? "[]")); } catch { /* ignore */ }
    const cand = (Array.isArray(candidates) ? candidates : []).slice(0, 5)
      .filter((c): c is { product_id: string; similarity: number } => !!c && isUuid((c as { product_id?: unknown }).product_id))
      .map((c) => ({ product_id: c.product_id, similarity: Number(c.similarity) || 0 }));
    const db = createServiceDb();
    const { data: me } = await g.supabase.rpc("current_user_name");
    const photo = await storeReviewPhoto(db, buffer);
    const { data, error } = await db.from("vision_reviews").insert({
      photo_path: photo.path, thumb_path: photo.thumbPath, note, candidates: cand, created_by: g.user.id, created_by_name: me ?? null,
    }).select("id, created_at").single();
    if (error) {
      await db.storage.from("product-images").remove([photo.path, photo.thumbPath]);
      throw new Error(error.message);
    }
    return json({ review: data }, 201);
  } catch (e) {
    return errorResponse(e);
  }
}
