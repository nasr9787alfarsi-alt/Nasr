import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { searchPhoto } from "@/server/vision/images.mjs";
import { embedImage, modelTag, toPgVector } from "@/server/vision/embed.mjs";
import { bandOf, BANDS, LOOKALIKE_GAP } from "@/server/vision/bands.mjs";
import { signPaths } from "@/server/vision/store.mjs";
import { errorResponse, rateLimited, readPhoto } from "@/server/vision/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

interface MatchRow {
  product_id: string; similarity: number; second_similarity: number | null; matched_images: number; image_id: string; image_thumb: string;
  name: string; part_number: string | null; sku: string | null; barcode: string | null; manufacturer: string | null; model: string | null;
  unit: string; cover_thumb: string | null; current_stock: number; active: boolean; stores: { store_id: string | null; store_name: string; quantity: number }[];
}

/**
 * Search by photo (multipart field "photo"). Any active staff member.
 * The photo is processed in memory only; it is NOT stored.
 */
export async function POST(req: Request) {
  const g = await requirePermission(req, null);
  if ("error" in g) return g.error;
  if (rateLimited(`search:${g.user.id}`, 30)) return json({ error: "Too many searches. Wait a minute and try again." }, 429);
  try {
    const t0 = Date.now();
    const { buffer } = await readPhoto(req);
    const small = await searchPhoto(buffer);
    const vec = await embedImage(small);
    const t1 = Date.now();
    const { data, error } = await g.supabase.rpc("vision_match", { p_embedding: toPgVector(vec), p_model: modelTag(), p_limit: 8 });
    if (error) throw new Error(error.message);
    const rows = (data ?? []) as MatchRow[];
    const urls = await signPaths(createServiceDb(), [...new Set(rows.map((r) => r.image_thumb).filter(Boolean))]);
    const results = rows.map((r) => ({
      ...r,
      similarity: Math.round(r.similarity * 1000) / 1000,
      band: bandOf(r.similarity),
      image_url: urls[r.image_thumb] ?? null,
    }));
    const lookalike = results.length > 1 && results[0].band !== "weak" && results[0].similarity - results[1].similarity < LOOKALIKE_GAP;
    return json({
      results, lookalike, best_band: results[0]?.band ?? "weak", thresholds: BANDS,
      timing_ms: { embed: t1 - t0, total: Date.now() - t0 },
    });
  } catch (e) {
    return errorResponse(e);
  }
}
