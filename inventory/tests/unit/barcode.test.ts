import { describe, expect, it } from "vitest";
import { expandUpcE, guessFormat, isPlausible, isValidGtin, normalizeBarcode } from "@/lib/barcode-core.mjs";

describe("GTIN check digits", () => {
  it("accepts valid EAN-13 / EAN-8 / UPC-A", () => {
    expect(isValidGtin("6291041500213")).toBe(true);
    expect(isValidGtin("4006381333931")).toBe(true);
    expect(isValidGtin("96385074")).toBe(true);
    expect(isValidGtin("036000291452")).toBe(true);
  });
  it("rejects a wrong check digit", () => {
    expect(isValidGtin("6291041500214")).toBe(false);
    expect(isPlausible("6291041500214", "ean_13")).toBe(false);
  });
});

describe("normalisation (same rules as SQL normalize_barcode)", () => {
  it("UPC-A and its EAN-13 form are the same product", () => {
    expect(normalizeBarcode("036000291452", "upc_a")).toBe(normalizeBarcode("0036000291452", "ean_13"));
  });
  it("expands UPC-E", () => {
    expect(expandUpcE("01234565")).toBe("012345000065");
    expect(normalizeBarcode("01234565", "upc_e")).toBe("0012345000065");
  });
  it("keeps EAN-8 and Code 128 values as-is (trimmed)", () => {
    expect(normalizeBarcode("96385074", "ean_8")).toBe("96385074");
    expect(normalizeBarcode("  INV0001000 ", "code_128")).toBe("INV0001000");
  });
  it("drops the GTIN-14 leading zero", () => {
    expect(normalizeBarcode("06291041500213")).toBe("6291041500213");
  });
  it("guesses manual input type", () => {
    expect(guessFormat("6291041500213")).toBe("ean_13");
    expect(guessFormat("036000291452")).toBe("upc_a");
    expect(guessFormat("CAB-001")).toBe("manual");
  });
});
