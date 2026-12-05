// Image embedding for visual product search.
//
// Model: DINOv2-small (Meta, Apache-2.0), ONNX export, run on the CPU with
// onnxruntime-node. Pre-processing is done with sharp, so no Python and no
// GPU are needed. The model files are downloaded once by
// `npm run vision:model` (pinned revision, SHA-256 verified) and nothing is
// fetched at runtime.
//
// Output: a 384-number vector, L2-normalised, so cosine similarity between
// two photos is a plain dot product (pgvector `<=>` operator).
import path from "node:path";
import { stat } from "node:fs/promises";
import sharp from "sharp";

export const EMBED_DIM = 384;
const MEAN = [0.485, 0.456, 0.406];
const STD = [0.229, 0.224, 0.225];

// Defaults chosen by measurement (tests/vision/eval.mjs, see README §17).
export const DEFAULTS = {
  variant: process.env.VISION_MODEL_VARIANT || "quantized", // "quantized" | "fp32"
  size: 224, // model input side (multiple of 14)
  fit: "pad", // "pad" keeps the whole photo; "crop" = centre crop
  pooling: "cls+mean", // "cls" | "mean" | "cls+mean"
};

/** Identifier stored next to each vector, so vectors from another
 *  model/configuration are never compared with these. */
export function modelTag(opts = DEFAULTS) {
  return `dinov2-small/${opts.variant}/${opts.size}/${opts.fit}/${opts.pooling}`;
}

export function modelDir() {
  return path.join(path.resolve(process.env.VISION_MODEL_DIR || "models"), "onnx-community/dinov2-small");
}

const sessions = new Map();
async function session(variant) {
  if (!sessions.has(variant)) {
    const file = path.join(modelDir(), "onnx", variant === "fp32" ? "model.onnx" : "model_quantized.onnx");
    const p = (async () => {
      try {
        await stat(file);
      } catch {
        throw new VisionUnavailable(`Image-search model not installed (${file}). Run: npm run vision:model`);
      }
      const ort = await import("onnxruntime-node");
      const threads = Number(process.env.VISION_THREADS) || 2;
      return ort.default.InferenceSession.create(file, {
        intraOpNumThreads: threads,
        interOpNumThreads: 1,
        graphOptimizationLevel: "all",
      });
    })();
    sessions.set(variant, p);
    p.catch(() => sessions.delete(variant));
  }
  return sessions.get(variant);
}

export class VisionUnavailable extends Error {
  name = "VisionUnavailable";
}

/** Returns true when the model files are present (does not load them). */
export async function visionAvailable(variant = DEFAULTS.variant) {
  try {
    await stat(path.join(modelDir(), "onnx", variant === "fp32" ? "model.onnx" : "model_quantized.onnx"));
    return true;
  } catch {
    return false;
  }
}

/** Decoded image -> float32 CHW tensor data, normalised for the model. */
async function pixels(input, size, fit) {
  let img = sharp(input, { failOn: "error", limitInputPixels: 40e6 }).rotate().removeAlpha();
  if (fit === "crop") {
    img = img.resize(size, size, { fit: "cover", position: "centre", kernel: "cubic" });
  } else {
    // Keep the whole object in view; pad with mid-grey (≈ 0 after normalising).
    img = img.resize(size, size, { fit: "contain", background: { r: 124, g: 116, b: 104 }, kernel: "cubic" });
  }
  const { data } = await img.toColourspace("srgb").raw().toBuffer({ resolveWithObject: true });
  const plane = size * size;
  const out = new Float32Array(3 * plane);
  for (let i = 0; i < plane; i++) {
    for (let c = 0; c < 3; c++) out[c * plane + i] = (data[i * 3 + c] / 255 - MEAN[c]) / STD[c];
  }
  return out;
}

function l2(v) {
  let s = 0;
  for (const x of v) s += x * x;
  const n = Math.sqrt(s) || 1;
  for (let i = 0; i < v.length; i++) v[i] /= n;
  return v;
}

/**
 * Embed one image (Buffer of any format sharp reads, or a file path).
 * @returns {Promise<Float32Array>} L2-normalised vector of length 384.
 */
export async function embedImage(input, opts = {}) {
  const o = { ...DEFAULTS, ...opts };
  const sess = await session(o.variant);
  const ort = (await import("onnxruntime-node")).default;
  const data = await pixels(input, o.size, o.fit);
  const res = await sess.run({ pixel_values: new ort.Tensor("float32", data, [1, 3, o.size, o.size]) });
  const h = res.last_hidden_state; // [1, 1 + patches, 384]
  const tokens = h.dims[1];
  const d = h.dims[2];
  const all = h.data;
  const cls = l2(Float32Array.from(all.subarray(0, d)));
  const mean = new Float32Array(d);
  for (let t = 1; t < tokens; t++) for (let i = 0; i < d; i++) mean[i] += all[t * d + i];
  l2(mean);
  if (o.pooling === "cls") return cls;
  if (o.pooling === "mean") return mean;
  const v = new Float32Array(d);
  for (let i = 0; i < d; i++) v[i] = cls[i] + mean[i];
  return l2(v);
}

/** pgvector text literal: "[0.1,0.2,...]" */
export function toPgVector(v) {
  return "[" + Array.from(v, (x) => x.toFixed(6)).join(",") + "]";
}

export function cosine(a, b) {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += a[i] * b[i];
  return s;
}
