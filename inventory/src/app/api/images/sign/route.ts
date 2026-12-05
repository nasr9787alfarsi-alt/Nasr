import { requirePermission, json } from "@/server/guard";
import { createServiceDb } from "@/server/db.mjs";
import { signPaths, SIGNED_URL_SECONDS } from "@/server/vision/store.mjs";

const SAFE = /^(products|reviews)\/[A-Za-z0-9/_.-]+$/;

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

/**
 * POST { paths: string[] } -> { urls: { [path]: signedUrl }, expires_in }
 * Only paths the signed-in user may see are signed: the lookup below runs with
 * the USER's database session, so row-level security decides (active staff see
 * product photos; identification-request photos only for the sender and
 * product editors). Anything else is silently left out.
 */
export async function POST(req: Request) {
  const g = await requirePermission(req, null);
  if ("error" in g) return g.error;
  let paths: string[] = [];
  try {
    const body = await req.json();
    // Same character rule as the database CHECK constraints .
    paths = Array.isArray(body?.paths) ? body.paths.filter((p: unknown) => typeof p === "string" && p.length < 200 && SAFE.test(p) && !p.includes("..")) : [];
  } catch { /* empty */ }
  paths = [...new Set(paths)].slice(0, 100);
  if (!paths.length) return json({ urls: {}, expires_in: SIGNED_URL_SECONDS });

  const productPaths = paths.filter((p) => p.startsWith("products/"));
  const reviewPaths = paths.filter((p) => p.startsWith("reviews/"));
  const allowed = new Set<string>();
  if (productPaths.length) {
    for (const col of ["path", "thumb_path"] as const) {
      const { data } = await g.supabase.from("product_images").select("path, thumb_path").in(col, productPaths);
      for (const r of data ?? []) { allowed.add(r.path); allowed.add(r.thumb_path); }
    }
  }
  if (reviewPaths.length) {
    for (const col of ["photo_path", "thumb_path"] as const) {
      const { data } = await g.supabase.from("vision_reviews").select("photo_path, thumb_path").in(col, reviewPaths);
      for (const r of data ?? []) { allowed.add(r.photo_path); allowed.add(r.thumb_path); }
    }
  }
  const ok = paths.filter((p) => allowed.has(p));
  try {
    const urls = await signPaths(createServiceDb(), ok);
    return json({ urls, expires_in: SIGNED_URL_SECONDS });
  } catch (e) {
    console.error("[images/sign]", e);
    return json({ error: "Could not load photos." }, 502);
  }
}
