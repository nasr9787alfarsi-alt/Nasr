#!/usr/bin/env node
// Visual-search accuracy evaluation (offline; no database needed).
//
//   node tests/vision/eval.mjs <manifest.json> [--configs all] [--out report.json]
//
// manifest.json: { "items": [ { "file": "abs/or/relative.jpg", "product": "id", "family": "mcb", ... } ] }
// Items of the same "product" are photos of the SAME physical item (different
// angle / light / background). Products with one photo act as distractors.
// "family" groups look-alike products (e.g. all DIN-rail breakers).
//
// Protocol (leave-one-out, like a technician's photo against the catalogue):
//   for every photo of a product that has >= 2 photos: remove it from the
//   catalogue, search with it, and record where the correct product ranks.
//   Synthetic variants (rotation, lighting, blur, crop, low JPEG quality,
//   perspective) of those photos are evaluated the same way and REPORTED
//   SEPARATELY as synthetic.
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import sharp from "sharp";
import { embedImage, cosine, DEFAULTS } from "../../src/server/vision/embed.mjs";

const args = process.argv.slice(2);
const manifestPath = args.find((a) => !a.startsWith("--"));
if (!manifestPath) { console.error("usage: eval.mjs manifest.json [--configs all] [--out report.json]"); process.exit(2); }
const outPath = args.includes("--out") ? args[args.indexOf("--out") + 1] : null;
const allConfigs = args.includes("--configs") && args[args.indexOf("--configs") + 1] === "all";
const base = path.dirname(path.resolve(manifestPath));
const manifest = JSON.parse(await readFile(manifestPath, "utf8"));
const items = manifest.items.map((it, i) => ({ ...it, i, abs: path.resolve(base, it.file) }));

const CONFIGS = allConfigs ? [
  { variant: "quantized", fit: "pad", pooling: "cls+mean" },
  { variant: "quantized", fit: "pad", pooling: "cls" },
  { variant: "quantized", fit: "pad", pooling: "mean" },
  { variant: "quantized", fit: "crop", pooling: "cls+mean" },
  { variant: "fp32", fit: "pad", pooling: "cls+mean" },
] : [{ variant: DEFAULTS.variant, fit: DEFAULTS.fit, pooling: DEFAULTS.pooling }];

// The production path: phone photo -> compressed ~800 px -> server 640 px -> model.
async function prep(buf) {
  return sharp(buf).rotate().resize(640, 640, { fit: "inside", withoutEnlargement: true }).jpeg({ quality: 90 }).toBuffer();
}
const SYNTH = {
  "rotate 25°": (b) => sharp(b).rotate(25, { background: "#808080" }).jpeg().toBuffer(),
  "dim light (60%)": (b) => sharp(b).modulate({ brightness: 0.6 }).jpeg().toBuffer(),
  "bright/washed (+45%)": (b) => sharp(b).modulate({ brightness: 1.45, saturation: 0.7 }).jpeg().toBuffer(),
  "warm light": (b) => sharp(b).tint({ r: 255, g: 215, b: 160 }).jpeg().toBuffer(),
  "blur (shaky)": (b) => sharp(b).blur(2.2).jpeg().toBuffer(),
  "tight crop 70%": async (b) => { const m = await sharp(b).metadata(); const w = Math.round(m.width * 0.7), h = Math.round(m.height * 0.7);
    return sharp(b).extract({ left: Math.round((m.width - w) / 2), top: Math.round((m.height - h) / 2), width: w, height: h }).jpeg().toBuffer(); },
  "low quality JPEG": (b) => sharp(b).resize(320).jpeg({ quality: 25 }).toBuffer(),
  "perspective/skew": (b) => sharp(b).affine([[1, 0.22], [0.08, 1]], { background: "#808080" }).jpeg().toBuffer(),
};

function rankProducts(q, gallery, excludeIdx) {
  const best = new Map();
  for (const g of gallery) {
    if (g.i === excludeIdx) continue;
    const s = cosine(q, g.v);
    if (!best.has(g.product) || best.get(g.product) < s) best.set(g.product, s);
  }
  return [...best.entries()].sort((a, b) => b[1] - a[1]);
}

function summarize(trials) {
  const n = trials.length;
  const top = (k) => trials.filter((t) => t.rank >= 1 && t.rank <= k).length / n;
  return { n, top1: top(1), top5: top(5), mrr: trials.reduce((s, t) => s + (t.rank ? 1 / t.rank : 0), 0) / n };
}

// Thresholds: the similarity of the top result decides the label.
function calibrate(trials) {
  const pts = trials.map((t) => ({ s: t.topSim, correct: t.rank === 1 })).sort((a, b) => b.s - a.s);
  const precisionAbove = (T) => { const a = pts.filter((p) => p.s >= T); return a.length ? { T, n: a.length, precision: a.filter((p) => p.correct).length / a.length, coverage: a.length / pts.length } : { T, n: 0, precision: null, coverage: 0 }; };
  const grid = []; for (let T = 0.3; T <= 0.9001; T += 0.025) grid.push(precisionAbove(Math.round(T * 1000) / 1000));
  const pick = (p) => grid.find((g) => g.precision !== null && g.precision >= p && g.n >= 5 && grid.filter((h) => h.T >= g.T).every((h) => h.precision === null || h.precision >= p - 0.02));
  return { grid, strongAt95: pick(0.95) ?? null, possibleAt70: pick(0.7) ?? null };
}

const report = { generated: new Date().toISOString(), host: { cpus: os.cpus().length, cpu: os.cpus()[0]?.model }, dataset: {}, configs: [] };
const byProduct = new Map();
for (const it of items) byProduct.set(it.product, [...(byProduct.get(it.product) ?? []), it]);
const queryProducts = [...byProduct.values()].filter((l) => l.length >= 2);
report.dataset = {
  photos: items.length, products: byProduct.size, products_with_multiple_photos: queryProducts.length,
  query_photos: queryProducts.reduce((s, l) => s + l.length, 0), distractor_products: byProduct.size - queryProducts.length,
  families: [...new Set(items.map((i) => i.family).filter(Boolean))].length,
};
console.log("dataset", report.dataset);

const raw = new Map();
for (const it of items) raw.set(it.i, await prep(await readFile(it.abs)));

for (const cfg of CONFIGS) {
  const t0 = Date.now();
  const gallery = [];
  for (const it of items) gallery.push({ ...it, v: await embedImage(raw.get(it.i), cfg) });
  const msPerPhoto = (Date.now() - t0) / items.length;
  const real = [];
  for (const list of queryProducts) for (const it of list) {
    const q = gallery.find((g) => g.i === it.i).v;
    const ranked = rankProducts(q, gallery, it.i);
    const rank = ranked.findIndex(([p]) => p === it.product) + 1;
    const wrongTop = rank === 1 ? ranked[1] : ranked[0];
    const famConfusion = rank !== 1 && it.family && items.find((x) => x.product === ranked[0][0])?.family === it.family;
    real.push({ file: it.file, product: it.product, family: it.family, rank, topSim: ranked[0][1], correctSim: ranked[rank - 1]?.[1] ?? null,
      bestWrong: wrongTop?.[0], bestWrongSim: wrongTop?.[1], famConfusion });
  }
  const synth = {};
  if (cfg === CONFIGS[0]) {
    for (const [name, fn] of Object.entries(SYNTH)) {
      const trials = [];
      for (const list of queryProducts) for (const it of list) {
        const q = await embedImage(await prep(await fn(raw.get(it.i))), cfg);
        const ranked = rankProducts(q, gallery, it.i);
        trials.push({ rank: ranked.findIndex(([p]) => p === it.product) + 1, topSim: ranked[0][1] });
      }
      synth[name] = summarize(trials);
    }
  }
  const families = {};
  for (const t of real) if (t.family) { (families[t.family] ??= []).push(t); }
  const entry = {
    config: cfg, ms_per_photo: Math.round(msPerPhoto), real: summarize(real),
    real_by_family: Object.fromEntries(Object.entries(families).map(([f, ts]) => [f, summarize(ts)])),
    lookalike_confusions: real.filter((t) => t.famConfusion).length,
    calibration: calibrate(real), synthetic: synth,
    failures: real.filter((t) => t.rank !== 1).map((t) => ({ file: t.file, product: t.product, rank: t.rank, topSim: +t.topSim.toFixed(3), correctSim: t.correctSim && +t.correctSim.toFixed(3), confusedWith: t.bestWrong })),
    pairs: real.map((t) => ({ rank: t.rank, topSim: +t.topSim.toFixed(4), correctSim: t.correctSim && +t.correctSim.toFixed(4) })),
  };
  report.configs.push(entry);
  const f = (x) => (x * 100).toFixed(1) + "%";
  console.log(`${cfg.variant}/${cfg.fit}/${cfg.pooling}: top-1 ${f(entry.real.top1)}  top-5 ${f(entry.real.top5)}  (n=${entry.real.n}, ${entry.ms_per_photo} ms/photo)`);
  for (const [k, v] of Object.entries(synth)) console.log(`   synthetic ${k.padEnd(22)} top-1 ${f(v.top1)}  top-5 ${f(v.top5)}`);
  if (entry.calibration.strongAt95) console.log(`   strong threshold (>=95% top-1 precision): ${entry.calibration.strongAt95.T} covers ${f(entry.calibration.strongAt95.coverage)}`);
  if (entry.calibration.possibleAt70) console.log(`   possible threshold (>=70%): ${entry.calibration.possibleAt70.T} covers ${f(entry.calibration.possibleAt70.coverage)}`);
}
if (outPath) await writeFile(outPath, JSON.stringify(report, null, 1));
