// Pure barcode helpers shared by the app and the Node test-suite.
// Keep in sync with SQL function public.normalize_barcode().

/** Format ids follow the W3C Barcode Detection API names. */
export const SUPPORTED_FORMATS = ["ean_13", "ean_8", "upc_a", "upc_e", "code_128", "code_39", "qr_code"];

export const FORMAT_LABELS = {
  ean_13: "EAN-13",
  ean_8: "EAN-8",
  upc_a: "UPC-A",
  upc_e: "UPC-E",
  code_128: "Code 128",
  code_39: "Code 39",
  qr_code: "QR Code",
  manual: "Manual",
};

/** GS1 mod-10 check digit validation (EAN-8, UPC-A, EAN-13, GTIN-14). */
export function isValidGtin(code) {
  if (!/^\d{8}$|^\d{12,14}$/.test(code)) return false;
  const digits = code.split("").map(Number);
  const check = digits.pop();
  let sum = 0;
  for (let i = digits.length - 1, w = 3; i >= 0; i--, w = w === 3 ? 1 : 3) sum += digits[i] * w;
  return (10 - (sum % 10)) % 10 === check;
}

/** Expand an 8-digit UPC-E (number system + 6 digits + check) to 12-digit UPC-A. */
export function expandUpcE(code) {
  if (!/^[01]\d{7}$/.test(code)) return code;
  const ns = code[0], d = code.slice(1, 7), check = code[7];
  const last = d[5];
  let body;
  if ("012".includes(last)) body = d.slice(0, 2) + last + "0000" + d.slice(2, 5);
  else if (last === "3") body = d.slice(0, 3) + "00000" + d.slice(3, 5);
  else if (last === "4") body = d.slice(0, 4) + "00000" + d[4];
  else body = d.slice(0, 5) + "0000" + last;
  return ns + body + check;
}

/**
 * Canonical key used for lookups/uniqueness. A product scanned as UPC-A
 * "036000291452" and as EAN-13 "0036000291452" is the same product.
 *  - 12 digits (UPC-A)            -> "0" + code  (GTIN-13)
 *  - UPC-E (format known)         -> expanded to UPC-A then GTIN-13
 *  - 14 digits starting with "0"  -> drop leading zero (GTIN-13)
 *  - anything else                -> trimmed as-is (Code128/39/QR are case-sensitive)
 */
export function normalizeBarcode(raw, format) {
  let code = String(raw ?? "").trim();
  if (format === "upc_e" && /^[01]\d{7}$/.test(code)) code = expandUpcE(code);
  if (/^\d{12}$/.test(code)) return "0" + code;
  if (/^0\d{13}$/.test(code)) return code.slice(1);
  return code;
}

/** Guess the symbology of a manually typed code (for display only). */
export function guessFormat(code) {
  const c = String(code ?? "").trim();
  if (/^\d{13}$/.test(c) && isValidGtin(c)) return "ean_13";
  if (/^\d{12}$/.test(c) && isValidGtin(c)) return "upc_a";
  if (/^\d{8}$/.test(c) && isValidGtin(c)) return "ean_8";
  return "manual";
}

/**
 * Sanity check for a value returned by a decoder. Retail symbologies must
 * have a correct check digit; this rejects the rare mis-decode.
 */
export function isPlausible(code, format) {
  if (!code) return false;
  switch (format) {
    case "ean_13": return /^\d{13}$/.test(code) && isValidGtin(code);
    case "ean_8": return /^\d{8}$/.test(code) && isValidGtin(code);
    case "upc_a": return /^\d{12}$/.test(code) && isValidGtin(code);
    case "upc_e": return (/^[01]\d{7}$/.test(code) && isValidGtin(expandUpcE(code))) || (/^\d{12,13}$/.test(code) && isValidGtin(code));
    default: return code.length > 0 && code.length <= 512;
  }
}

/** Map zxing-wasm ReadResult format names to Barcode Detection API names. */
export function fromZxingFormat(f) {
  return ({ EAN13: "ean_13", EAN8: "ean_8", UPCA: "upc_a", UPCE: "upc_e", Code128: "code_128", Code39: "code_39", Code39Std: "code_39", Code39Ext: "code_39", QRCode: "qr_code", QRCodeModel2: "qr_code" })[f] ?? f;
}
