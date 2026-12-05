import { after } from "next/server";
import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { addProductPhoto, indexPending } from "@/server/vision/store.mjs";
import { errorResponse, isUuid, rateLimited, readPhoto } from "@/server/vision/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Add a reference photo (multipart: photo, view_label?). Needs products.edit. */
export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!isUuid(id)) return json({ error: "Unknown product" }, 404);
  const g = await requirePermission(req, "products.edit");
  if ("error" in g) return g.error;
  if (rateLimited(`upload:${g.user.id}`, 60)) return json({ error: "Too many uploads. Wait a minute." }, 429);
  const { data: product } = await g.supabase.from("products").select("id").eq("id", id).maybeSingle();
  if (!product) return json({ error: "Unknown product" }, 404);
  try {
    const { buffer, form } = await readPhoto(req);
    const db = createServiceDb();
    const label = form.get("view_label");
    const image = await addProductPhoto(db, { productId: id, buffer, userId: g.user.id, viewLabel: typeof label === "string" ? label.trim() || null : null });
    // Indexing for search runs after the response is sent.
    after(() => indexPending(db, { ids: [image.id], limit: 1 }).catch((e: Error) => console.error("[vision index]", e.message)));
    return json({ image }, 201);
  } catch (e) {
    return errorResponse(e);
  }
}

/** Reorder: { order: [imageId, ...] } (first = cover photo). Needs products.edit. */
export async function PATCH(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!isUuid(id)) return json({ error: "Unknown product" }, 404);
  const g = await requirePermission(req, "products.edit");
  if ("error" in g) return g.error;
  const body = await req.json().catch(() => null);
  const order: unknown[] = Array.isArray(body?.order) ? body.order : [];
  if (!order.length || !order.every(isUuid)) return json({ error: "order must be a list of photo ids" }, 400);
  const db = createServiceDb();
  for (let i = 0; i < order.length; i++) {
    await db.from("product_images").update({ sort_order: i }).eq("id", order[i] as string).eq("product_id", id);
  }
  return json({ ok: true });
}
