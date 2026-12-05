import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { emptyTrash } from "@/server/vision/store.mjs";
import { isUuid } from "@/server/vision/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Delete a reference photo (row + files). Needs products.edit. */
export async function DELETE(req: Request, { params }: { params: Promise<{ id: string; imageId: string }> }) {
  const { id, imageId } = await params;
  if (!isUuid(id) || !isUuid(imageId)) return json({ error: "Unknown photo" }, 404);
  const g = await requirePermission(req, "products.edit");
  if ("error" in g) return g.error;
  const db = createServiceDb();
  const { data, error } = await db.from("product_images").delete().eq("id", imageId).eq("product_id", id).select("id");
  if (error) return json({ error: error.message }, 500);
  if (!data?.length) return json({ error: "Unknown photo" }, 404);
  // Files were queued by the database trigger; remove them now (retried by the worker if this fails).
  await emptyTrash(db).catch(() => {});
  return json({ ok: true });
}
