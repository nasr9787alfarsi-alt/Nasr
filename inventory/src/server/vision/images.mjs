// Photo validation and normalisation (server side, sharp/libvips).
//
// Every photo that is stored goes through normalizePhoto():
//  * the real file type is detected from its content (the browser's
//    Content-Type and file name are ignored) – JPEG, PNG or WebP only;
//  * size and pixel limits stop oversized or "decompression bomb" files;
//  * EXIF orientation is applied, then the image is re-encoded as a fresh
//    JPEG. Re-encoding drops ALL metadata – GPS position, camera serial
//    numbers, timestamps, XMP, embedded thumbnails – because sharp writes
//    none unless asked to;
//  * a large copy (max 1280 px) and a thumbnail (max 320 px) are produced.
import sharp from "sharp";

export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;
const MAX_PIXELS = 40_000_000;
const MIN_SIDE = 64;
const ALLOWED = new Set(["jpeg", "png", "webp"]);

export class PhotoError extends Error {
  constructor(message, status = 400) {
    super(message);
    this.status = status;
  }
}

/** Reads the image header and rejects anything that is not a usable photo. */
export async function inspectPhoto(buf) {
  if (!buf || !buf.length) throw new PhotoError("No photo received.");
  if (buf.length > MAX_UPLOAD_BYTES) throw new PhotoError("Photo is too large (max 10 MB).", 413);
  let meta;
  try {
    // Reads only the header (no pixel decoding), so the size check below runs
    // before any large allocation.
    meta = await sharp(buf, { failOn: "error", limitInputPixels: false }).metadata();
  } catch {
    throw new PhotoError("This file is not a supported photo. Use JPEG, PNG or WebP.", 415);
  }
  if (!ALLOWED.has(meta.format)) throw new PhotoError("This file is not a supported photo. Use JPEG, PNG or WebP.", 415);
  if (!meta.width || !meta.height || meta.width * meta.height > MAX_PIXELS) throw new PhotoError("Photo resolution is too large.", 413);
  if (Math.min(meta.width, meta.height) < MIN_SIDE) throw new PhotoError("Photo is too small. Take a closer, sharper photo.");
  if ((meta.pages ?? 1) > 1) throw new PhotoError("Animated or multi-page images are not supported.", 415);
  return meta;
}

function base(buf) {
  // .rotate() with no argument applies the EXIF orientation, then the output
  // carries no EXIF at all (no withMetadata/keepMetadata call).
  return sharp(buf, { failOn: "error", limitInputPixels: MAX_PIXELS }).rotate().flatten({ background: "#ffffff" }).toColourspace("srgb");
}

/**
 * @returns {Promise<{ large: Buffer, thumb: Buffer, width: number, height: number }>}
 */
export async function normalizePhoto(buf, { maxSide = 1280, thumbSide = 320 } = {}) {
  await inspectPhoto(buf);
  const large = await base(buf)
    .resize(maxSide, maxSide, { fit: "inside", withoutEnlargement: true })
    .jpeg({ quality: 82, progressive: true, chromaSubsampling: "4:2:0" })
    .toBuffer({ resolveWithObject: true });
  const thumb = await sharp(large.data)
    .resize(thumbSide, thumbSide, { fit: "inside", withoutEnlargement: true })
    .jpeg({ quality: 74, progressive: true })
    .toBuffer();
  return { large: large.data, thumb, width: large.info.width, height: large.info.height };
}

/** Smaller copy used only for searching (never stored). */
export async function searchPhoto(buf) {
  await inspectPhoto(buf);
  return base(buf).resize(640, 640, { fit: "inside", withoutEnlargement: true }).jpeg({ quality: 90 }).toBuffer();
}
