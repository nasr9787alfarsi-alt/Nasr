"use client";
/**
 * Barcode decoding engine.
 *
 *  - Android Chrome / Edge: native `BarcodeDetector` (Google ML Kit, hardware
 *    accelerated, excellent at EAN-13).
 *  - iPhone Safari, Firefox, desktop: ZXing-C++ compiled to WebAssembly
 *    (`zxing-wasm`), self-hosted from /wasm so it also works offline.
 *
 * Both return values that we validate (check digit) and normalise.
 */
import { SUPPORTED_FORMATS, fromZxingFormat, isPlausible, normalizeBarcode } from "./barcode-core.mjs";

export { FORMAT_LABELS, normalizeBarcode, guessFormat, isValidGtin } from "./barcode-core.mjs";

export interface RawDetection {
  rawValue: string;
  format: string;
}
export interface Detection extends RawDetection {
  normalized: string;
}
export type EngineName = "native" | "zxing";
export type EnginePreference = "auto" | EngineName;

export interface Engine {
  name: EngineName;
  detect(image: ImageData | HTMLCanvasElement): Promise<RawDetection[]>;
}

const ZXING_FORMATS = ["EAN13", "EAN8", "UPCA", "UPCE", "Code128", "Code39", "QRCode"] as const;

let zxingReady: Promise<typeof import("zxing-wasm/reader")> | null = null;
function loadZxing() {
  if (!zxingReady) {
    zxingReady = import("zxing-wasm/reader").then(async (mod) => {
      await mod.prepareZXingModule({
        overrides: {
          locateFile: (path: string, prefix: string) => (path.endsWith(".wasm") ? `/wasm/${path}` : prefix + path),
        },
        fireImmediately: true,
      });
      return mod;
    });
    zxingReady.catch(() => { zxingReady = null; });
  }
  return zxingReady;
}

/** Pre-load the WASM decoder (call early, e.g. when the scan page mounts). */
export function preloadDecoder() {
  loadZxing().catch(() => {});
}

async function createZxingEngine(): Promise<Engine> {
  const mod = await loadZxing();
  return {
    name: "zxing",
    async detect(image) {
      let data: ImageData;
      if (image instanceof ImageData) data = image;
      else data = image.getContext("2d", { willReadFrequently: true })!.getImageData(0, 0, image.width, image.height);
      const results = await mod.readBarcodes(data, {
        formats: [...ZXING_FORMATS],
        tryHarder: true,
        tryRotate: true,
        tryInvert: false,
        tryDownscale: true,
        maxNumberOfSymbols: 1,
      });
      return results.filter((r) => r.isValid).map((r) => ({ rawValue: r.text, format: fromZxingFormat(r.format) }));
    },
  };
}

interface NativeDetector {
  detect(src: ImageBitmapSource): Promise<{ rawValue: string; format: string }[]>;
}
type NativeCtor = (new (o: { formats: string[] }) => NativeDetector) & { getSupportedFormats(): Promise<string[]> };

async function createNativeEngine(): Promise<Engine | null> {
  const Ctor = (globalThis as unknown as { BarcodeDetector?: NativeCtor }).BarcodeDetector;
  if (!Ctor) return null;
  try {
    const supported = await Ctor.getSupportedFormats();
    // Only trust the native detector if it handles the retail formats.
    if (!["ean_13", "ean_8", "upc_a", "code_128"].every((f) => supported.includes(f))) return null;
    const det = new Ctor({ formats: SUPPORTED_FORMATS.filter((f) => supported.includes(f)) });
    return {
      name: "native",
      async detect(image) {
        const res = await det.detect(image as ImageBitmapSource);
        return res.map((r) => ({ rawValue: r.rawValue, format: r.format }));
      },
    };
  } catch {
    return null;
  }
}

export function getEnginePreference(): EnginePreference {
  if (typeof localStorage === "undefined") return "auto";
  const v = localStorage.getItem("scanner.engine");
  return v === "native" || v === "zxing" ? v : "auto";
}
export function setEnginePreference(v: EnginePreference) {
  localStorage.setItem("scanner.engine", v);
}

export async function createEngine(pref: EnginePreference = getEnginePreference()): Promise<Engine> {
  if (pref !== "zxing") {
    const native = await createNativeEngine();
    if (native) return native;
  }
  return createZxingEngine();
}

/** Validate + normalise a raw decoder result. Returns null for implausible reads. */
export function toDetection(r: RawDetection): Detection | null {
  const value = r.rawValue?.trim();
  if (!value || !isPlausible(value, r.format)) return null;
  return { rawValue: value, format: r.format, normalized: normalizeBarcode(value, r.format) };
}

/** Candidate lookup keys for a code (handles UPC-E typed manually, etc.). */
export function lookupKeys(code: string, format?: string | null): string[] {
  const keys = new Set<string>([normalizeBarcode(code, format)]);
  if (/^[01]\d{7}$/.test(code.trim())) keys.add(normalizeBarcode(code, "upc_e"));
  keys.add(code.trim());
  return [...keys].filter(Boolean);
}

/** Decode a still photo (fallback when live camera is not possible). */
export async function decodeImageFile(file: File): Promise<Detection | null> {
  const bitmap = await createImageBitmap(file);
  const maxSide = 2000;
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d")!.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close?.();
  for (const pref of ["auto", "zxing"] as const) {
    const engine = await createEngine(pref);
    const res = await engine.detect(canvas);
    for (const r of res) {
      const d = toDetection(r);
      if (d) return d;
    }
  }
  return null;
}

const ONE_D = new Set(["ean_13", "ean_8", "upc_a", "upc_e", "code_128", "code_39"]);
export const isLinear = (format: string) => ONE_D.has(format);
