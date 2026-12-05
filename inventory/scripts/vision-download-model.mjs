#!/usr/bin/env node
// Downloads the image-search model (DINOv2-small, ONNX export, Apache-2.0) from
// Hugging Face at a PINNED revision and verifies every file's SHA-256 before
// it is used. Run once per server:  npm run vision:model
//
// Destination: $VISION_MODEL_DIR (default ./models) / onnx-community/dinov2-small/
// The files never change after download; nothing is fetched at runtime.
import { createHash } from "node:crypto";
import { mkdir, readFile, rename, writeFile, stat } from "node:fs/promises";
import path from "node:path";

export const MODEL_ID = "onnx-community/dinov2-small";
export const REVISION = "8b1f705a3a7f6f062f6bdd21986c1583d3ef105d";
// sha256 of each file at REVISION (8-bit quantized weights, 24 MB).
export const FILES = {
  "onnx/model_quantized.onnx": "c179f8f7f592449c4c1bca4cd124a7538021428c5ffb89afde9503935b197efb",
};
// Optional full-precision weights (not used by default; see README §17).
const OPTIONAL = { "onnx/model.onnx": "f22797eabf810a75e41de68d378541ebea372122b25c4ce3ef25ff618250c20a" };

const root = path.resolve(process.env.VISION_MODEL_DIR || "models");
const dir = path.join(root, MODEL_ID);
const wantFull = process.argv.includes("--full");

async function sha(file) {
  return createHash("sha256").update(await readFile(file)).digest("hex");
}

async function fetchOne(rel, expected) {
  const dest = path.join(dir, rel);
  try {
    await stat(dest);
    if ((await sha(dest)) === expected) { console.log(`ok      ${rel}`); return; }
    console.log(`mismatch ${rel} – downloading again`);
  } catch { /* not present */ }
  const url = `https://huggingface.co/${MODEL_ID}/resolve/${REVISION}/${rel}`;
  const res = await fetch(url, { redirect: "follow" });
  if (!res.ok) throw new Error(`${rel}: HTTP ${res.status}`);
  const buf = Buffer.from(await res.arrayBuffer());
  const got = createHash("sha256").update(buf).digest("hex");
  if (got !== expected) throw new Error(`${rel}: SHA-256 mismatch (got ${got}). File rejected.`);
  await mkdir(path.dirname(dest), { recursive: true });
  await writeFile(dest + ".part", buf);
  await rename(dest + ".part", dest);
  console.log(`fetched ${rel} (${(buf.length / 1e6).toFixed(1)} MB)`);
}

const files = { ...FILES, ...(wantFull ? OPTIONAL : {}) };
try {
  for (const [rel, h] of Object.entries(files)) await fetchOne(rel, h);
  console.log(`Model ready in ${dir}`);
} catch (e) {
  console.error(`Model download failed: ${e.message}`);
  process.exit(1);
}
