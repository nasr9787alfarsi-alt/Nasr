// Photo pipeline tests (run via tests/vision/run.sh): REAL PostgreSQL with all
// migrations + the Supabase stub (with storage emulation) + the real model.
// Covers: file validation, metadata/GPS stripping, private storage, indexing,
// signed URLs, cleanup, legacy photos, and the search function end to end.
import pg from "pg";
import sharp from "sharp";
import { createClient } from "@supabase/supabase-js";
import { inspectPhoto, normalizePhoto, searchPhoto, PhotoError } from "../../src/server/vision/images.mjs";
import { embedImage, modelTag, toPgVector, cosine } from "../../src/server/vision/embed.mjs";
import { addProductPhoto, emptyTrash, indexPending, queueReindex, signPaths, storeReviewPhoto, BUCKET } from "../../src/server/vision/store.mjs";
import { bandOf } from "../../src/server/vision/bands.mjs";
import { part } from "./fixtures.mjs";

const API = process.env.SUPABASE_TEST_URL;
const ADMIN = "00000000-0000-0000-0000-00000000000a";
const AHMED = "00000000-0000-0000-0000-00000000000c";
let failures = 0, passes = 0;
const ok = (cond, label, extra) => {
  if (cond) { passes++; console.log(`PASS: ${label}`); }
  else { failures++; console.log(`FAIL: ${label}${extra !== undefined ? ` — ${JSON.stringify(extra).slice(0, 400)}` : ""}`); }
};
const rejects = async (fn, label, re) => {
  try { await fn(); ok(false, label, "did not throw"); }
  catch (e) { ok(!re || re.test(e.message), label, e.message); }
};

const pool = new pg.Pool({ database: "postgres", user: "postgres", max: 5 });
const q = async (sql, params) => (await pool.query(sql, params)).rows;
const db = createClient(API, "service-role-test-key", { auth: { persistSession: false, autoRefreshToken: false } });
const ahmed = createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false }, global: { headers: { Authorization: `Bearer tok-${AHMED}` } } });
const anon = createClient(API, "anon", { auth: { persistSession: false, autoRefreshToken: false } });

// ------------------------------------------------------------ validation ----
{
  const good = await part();
  const meta = await inspectPhoto(good);
  ok(meta.format === "jpeg", "valid JPEG accepted");
  await rejects(() => inspectPhoto(Buffer.from("<html><script>alert(1)</script></html>")), "HTML disguised as photo rejected", /not a supported photo/);
  await rejects(() => inspectPhoto(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500"><script>alert(1)</script></svg>')), "SVG rejected (could carry script)", /not a supported photo/);
  const gif = await sharp({ create: { width: 200, height: 200, channels: 3, background: "#fff" } }).gif().toBuffer();
  await rejects(() => inspectPhoto(gif), "GIF rejected", /not a supported photo/);
  const tiff = await sharp({ create: { width: 200, height: 200, channels: 3, background: "#fff" } }).tiff().toBuffer();
  await rejects(() => inspectPhoto(tiff), "TIFF rejected", /not a supported photo/);
  const tiny = await sharp({ create: { width: 40, height: 40, channels: 3, background: "#fff" } }).jpeg().toBuffer();
  await rejects(() => inspectPhoto(tiny), "tiny image rejected", /too small/);
  await rejects(() => inspectPhoto(Buffer.alloc(11 * 1024 * 1024, 1)), "file over 10 MB rejected", /too large/);
  // "decompression bomb": a small PNG that claims 10000 x 10000 pixels
  const bomb = await sharp({ create: { width: 10000, height: 10000, channels: 3, background: "#fff" } }).png({ compressionLevel: 9 }).toBuffer();
  ok(bomb.length < 2_000_000, "bomb test file is small on disk", bomb.length);
  await rejects(() => inspectPhoto(bomb), "100-megapixel image rejected (decompression bomb)", /too large|resolution/i);
  await rejects(() => inspectPhoto(good.subarray(0, 300)), "truncated/corrupt JPEG rejected", /not a supported photo/);
  ok(new PhotoError("x").status === 400, "PhotoError carries HTTP status");
}

// ------------------------------------------------- metadata + orientation ----
{
  const withGps = await sharp(await part({ label: "GPS" })).jpeg()
    .withExif({ IFD0: { Artist: "SECRET-ARTIST", Make: "PhoneCo", Model: "Cam-9000" }, IFD3: { GPSLatitudeRef: "N", GPSLatitude: "23/1 35/1 0/1", GPSLongitudeRef: "E", GPSLongitude: "58/1 24/1 0/1" } })
    .toBuffer();
  const before = await sharp(withGps).metadata();
  ok(!!before.exif && withGps.includes("SECRET-ARTIST"), "test photo really contains EXIF + GPS");
  const n = await normalizePhoto(withGps);
  for (const [name, buf] of [["large", n.large], ["thumbnail", n.thumb]]) {
    const m = await sharp(buf).metadata();
    ok(!m.exif && !m.xmp && !m.iptc, `${name}: no EXIF/XMP/IPTC after processing`);
    ok(!buf.includes("SECRET-ARTIST") && !buf.includes("PhoneCo") && !buf.includes("Cam-9000"), `${name}: camera/owner text gone from the file bytes`);
  }
  const sideways = await sharp(await part({ w: 800, h: 600 })).jpeg().withMetadata({ orientation: 6 }).toBuffer();
  const r = await normalizePhoto(sideways);
  ok(r.width === 600 && r.height === 800, "EXIF rotation applied before stripping", [r.width, r.height]);
  const big = await normalizePhoto(await part({ w: 4000, h: 3000 }));
  ok(big.width === 1280 && big.height === 960, "large photo resized to 1280 px", [big.width, big.height]);
  ok((await sharp(big.thumb).metadata()).width === 320, "thumbnail 320 px");
  ok(big.large.length < 400_000 && big.thumb.length < 40_000, "sizes suited to mobile data", [big.large.length, big.thumb.length]);
  const png = await sharp(await part()).png().toBuffer();
  ok((await sharp((await normalizePhoto(png)).large).metadata()).format === "jpeg", "PNG converted to JPEG");
  const s = await searchPhoto(await part({ w: 3000, h: 2000 }));
  ok((await sharp(s).metadata()).width === 640, "search copy scaled to 640 px");
}

// ------------------------------------------------------------- embedding ----
const A = await part({ label: "C16", accent: "#1f6feb" });
const A2 = await sharp(A).rotate(8, { background: "#7a7a7a" }).modulate({ brightness: 1.15 }).jpeg().toBuffer();
const B = await part({ shape: "circle", body: "#d22", accent: "#ff0", label: "STOP", bg: "#ddd" });
{
  const va = await embedImage(A), va2 = await embedImage(A2), vb = await embedImage(B), va3 = await embedImage(A);
  ok(va.length === 384, "embedding has 384 numbers");
  ok(Math.abs(cosine(va, va) - 1) < 1e-4, "embedding is L2-normalised");
  ok(cosine(va, va3) > 0.9999, "embedding is deterministic");
  ok(cosine(va, va2) > cosine(va, vb), "same part (rotated, brighter) is closer than a different part", { same: cosine(va, va2), diff: cosine(va, vb) });
  ok(toPgVector(va).startsWith("[") && toPgVector(va).split(",").length === 384, "pgvector literal");
  ok(bandOf(0.9) === "strong" && bandOf(0.7) === "possible" && bandOf(0.1) === "weak", "band labels");
}

// --------------------------------------------- private storage + indexing ----
const [{ id: productA }] = await q("select id from products where sku = 'CAB-001'");
const [{ id: productB }] = await q(`select (product_create(jsonb_build_object('name', 'Emergency stop button', 'part_number', 'XB4-BS8445'), 0) -> 'product' ->> 'id')::uuid as id
  from (select set_config('request.jwt.claim.sub', '${ADMIN}', false)) x`);
{
  const img = await addProductPhoto(db, { productId: productA, buffer: A, userId: ADMIN, viewLabel: "front" });
  ok(img.status === "pending" && img.path.startsWith(`products/${productA}/`), "photo stored privately and queued for indexing", img);
  const [obj] = await q("select count(*)::int as n from storage.objects where bucket_id = $1 and name in ($2, $3)", [BUCKET, img.path, img.thumb_path]);
  ok(obj.n === 2, "large + thumbnail written to the bucket");
  const prod = (await q("select image_url from products where id = $1", [productA]))[0];
  ok(prod.image_url === img.thumb_path, "product cover points to the thumbnail path (not a public URL)");
  const stored = Buffer.from(await (await fetch(`${API}/__stub/file/${img.path}`)).arrayBuffer());
  ok(!(await sharp(stored).metadata()).exif, "file in storage has no EXIF");

  // Browsers cannot reach the bucket directly.
  const { data: anonDl, error: anonErr } = await anon.storage.from(BUCKET).download(img.path);
  ok(!anonDl && !!anonErr, "anonymous download refused");
  const { data: techDl } = await ahmed.storage.from(BUCKET).download(img.path);
  ok(!techDl, "signed-in technician cannot download directly either (server signs)");
  const { error: upErr } = await ahmed.storage.from(BUCKET).upload("products/evil.jpg", A, { contentType: "image/jpeg" });
  ok(!!upErr, "technician cannot upload straight to the bucket");
  const pub = await fetch(`${API}/storage/v1/object/public/${BUCKET}/${img.path}`);
  ok(pub.status >= 400, "no public URL works", pub.status);

  // Index.
  const r = await indexPending(db, { ids: [img.id] });
  ok(r.indexed === 1, "photo indexed", r);
  const [row] = await q("select status, embedding_model, embedding is not null as has from product_images where id = $1", [img.id]);
  ok(row.status === "ready" && row.has && row.embedding_model === modelTag(), "embedding stored with model tag", row);

  // more photos
  const imgA2 = await addProductPhoto(db, { productId: productA, buffer: A2, userId: ADMIN, viewLabel: "side" });
  const imgB = await addProductPhoto(db, { productId: productB, buffer: B, userId: ADMIN });
  ok((await indexPending(db)).indexed === 2, "background sweep indexes the rest");
  ok((await indexPending(db)).indexed === 0, "nothing left to index");

  // Search as the technician (RLS + function permission), through the API.
  const v = await embedImage(await searchPhoto(await sharp(A).resize(500).modulate({ brightness: 0.85 }).jpeg().toBuffer()));
  const { data: hits, error: hitErr } = await ahmed.rpc("vision_match", { p_embedding: toPgVector(v), p_model: modelTag(), p_limit: 8 });
  ok(!hitErr && hits?.[0]?.product_id === productA, "search finds the right product first", hitErr ?? hits?.map((h) => [h.name, h.similarity]));
  ok(hits?.[0]?.matched_images === 2, "both reference photos of the product matched");
  ok(Array.isArray(hits?.[0]?.stores) && hits[0].stores[0]?.quantity === 24, "stock per store in the result", hits?.[0]?.stores);
  const { error: anonSearch } = await anon.rpc("vision_match", { p_embedding: toPgVector(v), p_model: modelTag(), p_limit: 8 });
  ok(!!anonSearch, "anonymous search refused");

  // Signed URLs: work, expire, and are bound to the file.
  const urls = await signPaths(db, [img.thumb_path, imgB.path]);
  ok(Object.keys(urls).length === 2, "signed URLs issued");
  const got = await fetch(urls[img.thumb_path]);
  ok(got.status === 200 && (await got.arrayBuffer()).byteLength > 1000, "signed URL serves the photo");
  const tampered = urls[img.thumb_path].replace(img.thumb_path, imgB.thumb_path);
  ok((await fetch(tampered)).status >= 400, "signed URL cannot be reused for another photo");
  const { data: short } = await db.storage.from(BUCKET).createSignedUrls([img.thumb_path], 1);
  await new Promise((res) => setTimeout(res, 2100));
  ok((await fetch(short[0].signedUrl)).status >= 400, "signed URL stops working after it expires");

  // Re-index after a model/config change.
  await q("update product_images set embedding_model = 'old-model' where id = $1", [imgB.id]);
  ok((await queueReindex(db)) === 1, "photos from an older model are queued again");
  ok((await indexPending(db)).indexed === 1, "and re-indexed");

  // Delete: row, cover, files.
  await db.from("product_images").delete().eq("id", img.id);
  ok((await q("select image_url from products where id = $1", [productA]))[0].image_url === imgA2.thumb_path, "next photo becomes the cover");
  const t = await emptyTrash(db);
  ok(t.removed === 2, "deleted photo's files removed from storage", t);
  ok((await q("select count(*)::int n from storage.objects where name in ($1, $2)", [img.path, img.thumb_path]))[0].n === 0, "no orphan files left");

  // Too many photos.
  await q("insert into product_images (product_id, path, thumb_path, sort_order) select $1, 'products/x/' || g || '.jpg', 'products/x/' || g || '_t.jpg', g from generate_series(1, 11) g", [productB]);
  await rejects(() => addProductPhoto(db, { productId: productB, buffer: B, userId: ADMIN }), "max 12 photos per product", /at most 12/);
  await q("delete from product_images where path like 'products/x/%'");
  await q("delete from image_trash");
}

// ---------------------------------------------------------- legacy photo ----
{
  // A photo uploaded by the old version: public-bucket file, no thumbnail, EXIF still inside.
  const legacy = await sharp(B).jpeg().withExif({ IFD0: { Artist: "OLD-UPLOADER" } }).toBuffer();
  await db.storage.from(BUCKET).upload("products/legacy-1.jpg", legacy, { contentType: "image/jpeg" });
  const [{ id }] = await q("insert into product_images (product_id, path, thumb_path, source) values ($1, 'products/legacy-1.jpg', 'products/legacy-1.jpg', 'legacy') returning id", [productB]);
  ok((await indexPending(db, { ids: [id] })).indexed === 1, "legacy photo indexed");
  const [row] = await q("select path, thumb_path, status from product_images where id = $1", [id]);
  ok(row.status === "ready" && row.path.startsWith(`products/${productB}/`) && row.thumb_path.endsWith("_t.jpg"), "legacy photo re-encoded with a thumbnail", row);
  const file = Buffer.from(await (await fetch(`${API}/__stub/file/${row.path}`)).arrayBuffer());
  ok(!file.includes("OLD-UPLOADER"), "legacy photo metadata stripped");
  ok((await emptyTrash(db)).removed === 1, "old legacy file removed");
}

// --------------------------------------------------- identification flow ----
{
  const rp = await storeReviewPhoto(db, A2);
  ok(rp.path.startsWith("reviews/"), "request photo stored under reviews/");
  await db.from("vision_reviews").insert({ photo_path: rp.path, thumb_path: rp.thumbPath, created_by: AHMED, created_by_name: "Ahmed" });
  const { data: mine } = await ahmed.from("vision_reviews").select("id");
  ok(mine?.length === 1, "sender sees their request");
  const { data: none } = await anon.from("vision_reviews").select("id");
  ok(!none?.length, "anonymous sees nothing");
}

await pool.end();
console.log(`\n${passes} passed, ${failures} failed`);
if (failures) process.exit(1);
console.log("ALL VISION PIPELINE TESTS PASSED");
