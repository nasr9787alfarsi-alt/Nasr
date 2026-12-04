export declare const SUPPORTED_FORMATS: string[];
export declare const FORMAT_LABELS: Record<string, string>;
export declare function isValidGtin(code: string): boolean;
export declare function expandUpcE(code: string): string;
export declare function normalizeBarcode(raw: string, format?: string | null): string;
export declare function guessFormat(code: string): string;
export declare function isPlausible(code: string, format: string): boolean;
export declare function fromZxingFormat(f: string): string;
