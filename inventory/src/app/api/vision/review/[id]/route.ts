import { after } from "next/server";
import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { indexPending, promoteReviewPhoto } from "@/server/vision/store.mjs";
import { errorResponse, isUuid } from "@/server/vision/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/**
 * Close an identification request. Needs products.edit.
 * { action: "resolve", product_id, add_as_reference?: boolean, note? } | { action: "dismiss", note? }
 */
export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!isUuid(id)) return json({ error: "Unknown request" }, 404);
  const g = await requirePermission(req, "products.edit");
  if ("error" in g) return g.error;
  const body = await req.json().catch(() => null);
  const action = body?.action;
  const note = typeof body?.note === "string" ? body.note.trim().slice(0, 500) || null : null;
  if (action !== "resolve" && action !== "dismiss") return json({ error: "action must be resolve or dismiss" }, 400);
  if (action === "resolve" && !isUuid(body?.product_id)) return json({ error: "Choose the product" }, 400);
  const db = createServiceDb();
  const { data: review } = await db.from("vision_reviews").select("*").eq("id", id).maybeSingle();
  if (!review) return json({ error: "Unknown request" }, 404);
  if (review.status !== "open") return json({ error: "This request is already closed." }, 409);
  try {
    let added = false;
    let imageId: string | null = null;
    if (action === "resolve") {
      const { data: product } = await db.from("products").select("id").eq("id", body.product_id).maybeSingle();
      if (!product) return json({ error: "Unknown product" }, 404);
      if (body.add_as_reference) {
        const image = await promoteReviewPhoto(db, { reviewPath: review.photo_path, productId: body.product_id, userId: g.user.id });
        added = true;
        imageId = image.id;
      }
    }
    const { error } = await db.from("vision_reviews").update({
      status: action === "resolve" ? "resolved" : "dismissed", resolved_product_id: action === "resolve" ? body.product_id : null,
      resolution_note: note, added_as_reference: added, resolved_by: g.user.id, resolved_at: new Date().toISOString(),
    }).eq("id", id).eq("status", "open");
    if (error) throw new Error(error.message);
    if (imageId) after(() => indexPending(db, { ids: [imageId!], limit: 1 }).catch(() => {}));
    return json({ ok: true, added_as_reference: added });
  } catch (e) {
    return errorResponse(e);
  }
}
