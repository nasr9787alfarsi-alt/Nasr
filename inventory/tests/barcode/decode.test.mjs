/**
 * Barcode engine test.
 *
 * Generates real barcode images (bwip-js) for every symbology the app must
 * support, degrades them (blur, rotation, noise, low contrast, downscale —
 * simulating a phone camera) with ffmpeg, and decodes them with the exact
 * engine the scanner uses on iPhone/Safari (ZXing-C++ WebAssembly, via the
 * `barcode-detector` ponyfill). It also checks our normalisation rules.
 *
 *   node tests/barcode/decode.test.mjs
 */
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";
import bwipjs from "bwip-js";
import { prepareZXingModule, readBarcodes } from "zxing-wasm/reader";
import { normalizeBarcode, expandUpcE, isValidGtin, isPlausible, fromZxingFormat } from "../../src/lib/barcode-core.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const wasm = readFileSync(join(here, "../../node_modules/zxing-wasm/dist/reader/zxing_reader.wasm"));
prepareZXingModule({
  overrides: {
    instantiateWasm(imports, ok) {
      WebAssembly.instantiate(wasm, imports).then(({ instance }) => ok(instance));
      return {};
    },
  },
});

// Same reader formats the app's scanner requests (see src/lib/barcode.ts).
const FORMATS = ["EAN13", "EAN8", "UPCA", "UPCE", "Code128", "Code39", "QRCode"];

const CASES = [
  { name: "EAN-13", bcid: "ean13", text: "6291041500213", expect: "6291041500213", fmt: ["ean_13"] },
  { name: "EAN-13 (leading 0)", bcid: "ean13", text: "0012345678905", expect: "0012345678905", fmt: ["ean_13", "upc_a"] },
  { name: "EAN-13 #2", bcid: "ean13", text: "4006381333931", expect: "4006381333931", fmt: ["ean_13"] },
  { name: "EAN-8", bcid: "ean8", text: "96385074", expect: "96385074", fmt: ["ean_8"] },
  { name: "UPC-A", bcid: "upca", text: "036000291452", expect: "036000291452", fmt: ["upc_a", "ean_13"] },
  { name: "UPC-E", bcid: "upce", text: "01234565", expect: "01234565", fmt: ["upc_e"] },
  { name: "Code 128", bcid: "code128", text: "CAB-001", expect: "CAB-001", fmt: ["code_128"] },
  { name: "Code 128 internal", bcid: "code128", text: "INV-000042", expect: "INV-000042", fmt: ["code_128"] },
  { name: "Code 39", bcid: "code39", text: "TOOL-77", expect: "TOOL-77", fmt: ["code_39"] },
  { name: "QR", bcid: "qrcode", text: "INV-000042", expect: "INV-000042", fmt: ["qr_code"] },
];

// Camera-like degradations applied with ffmpeg.
const DEGRADE = {
  clean: null,
  blur: "gblur=sigma=1.6",
  "rotate 12°": "rotate=12*PI/180:fillcolor=white:ow=rotw(12*PI/180):oh=roth(12*PI/180)",
  noise: "noise=alls=28:allf=t",
  "low contrast": "eq=contrast=0.35:brightness=0.12",
  "small (60%)": "scale=iw*0.6:ih*0.6",
  "blur+noise+tilt": "rotate=-7*PI/180:fillcolor=white,gblur=sigma=1.2,noise=alls=20:allf=t,eq=contrast=0.6",
  "upside down": "rotate=PI:fillcolor=white",
};

const tmp = join(tmpdir(), "inv-barcode-test");
mkdirSync(tmp, { recursive: true });

let pass = 0, fail = 0;
for (const c of CASES) {
  const png = await bwipjs.toBuffer({ bcid: c.bcid, text: c.text, scale: 3, height: 14, includetext: true, paddingwidth: 10, paddingheight: 10, backgroundcolor: "FFFFFF" });
  const src = join(tmp, `${c.bcid}-${c.text}.png`);
  writeFileSync(src, png);
  for (const [dname, filter] of Object.entries(DEGRADE)) {
    let img = png;
    if (filter) {
      const out = join(tmp, `${c.bcid}-${c.text}-${dname.replace(/\W/g, "")}.png`);
      execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", src, "-vf", `format=rgb24,${filter}`, out]);
      img = readFileSync(out);
    }
    const res = await readBarcodes(new Uint8Array(img), { formats: FORMATS, tryHarder: true, maxNumberOfSymbols: 1 });
    const r = res[0];
    const fmt = r ? fromZxingFormat(r.format) : null;
    const okFmt = c.fmt.includes(fmt);
    const ok = r && r.isValid && okFmt && isPlausible(r.text, fmt) &&
      normalizeBarcode(r.text, fmt) === normalizeBarcode(c.expect, c.fmt[0]);
    if (ok) pass++; else fail++;
    console.log(`${ok ? "PASS" : "FAIL"}  ${c.name.padEnd(20)} ${dname.padEnd(13)} -> ${r ? `${r.format} ${r.text}` : "(nothing)"}`);
  }
}

// Normalisation rules (mirror of src/lib/barcode.ts + SQL normalize_barcode()).
const N = [
  [normalizeBarcode("036000291452", "upc_a"), "0036000291452"],
  [normalizeBarcode("0036000291452", "ean_13"), "0036000291452"],
  [normalizeBarcode("01234565", "upc_e"), "0012345000065"],
  [expandUpcE("01234565"), "012345000065"],
  [normalizeBarcode("96385074", "ean_8"), "96385074"],
  [normalizeBarcode(" cab-001 ", "code_128"), "cab-001"],
  [String(isValidGtin("6291041500213")), "true"],
  [String(isValidGtin("6291041500214")), "false"],
];
for (const [got, want] of N) {
  const ok = got === want; ok ? pass++ : fail++;
  console.log(`${ok ? "PASS" : "FAIL"}  normalize -> ${got} (want ${want})`);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
