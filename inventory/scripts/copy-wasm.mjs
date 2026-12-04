// Copies the ZXing-C++ WebAssembly reader into /public so the scanner is
// self-hosted (works offline / behind firewalls, no CDN dependency).
import { copyFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const src = join(root, "node_modules/zxing-wasm/dist/reader/zxing_reader.wasm");
const destDir = join(root, "public/wasm");
if (!existsSync(src)) {
  console.warn("[copy-wasm] zxing_reader.wasm not found, skipping");
  process.exit(0);
}
mkdirSync(destDir, { recursive: true });
copyFileSync(src, join(destDir, "zxing_reader.wasm"));
console.log("[copy-wasm] public/wasm/zxing_reader.wasm ready");
