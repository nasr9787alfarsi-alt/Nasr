import { json, requirePermission } from "@/server/guard";
import { modelTag, visionAvailable } from "@/server/vision/embed.mjs";
import { BANDS } from "@/server/vision/bands.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/** Is image search usable on this server? + indexing counts. */
export async function GET(req: Request) {
  const g = await requirePermission(req, null);
  if ("error" in g) return g.error;
  const { data: counts } = await g.supabase.rpc("vision_status");
  return json({ available: await visionAvailable(), model: modelTag(), thresholds: BANDS, counts });
}
