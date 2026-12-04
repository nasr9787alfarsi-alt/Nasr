"use client";
import { getSupabase } from "./supabase/client";
import { newRequestId } from "./format";
import { toAppError } from "./errors";

/** Resize + compress a photo on the device before upload (saves mobile data). */
export async function compressImage(file: File, maxSide = 1024, quality = 0.82): Promise<Blob> {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d")!.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close?.();
  return await new Promise<Blob>((resolve, reject) =>
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("Image compression failed"))), "image/jpeg", quality));
}

export async function uploadProductImage(file: File): Promise<string> {
  const blob = await compressImage(file);
  const path = `products/${newRequestId()}.jpg`;
  const sb = getSupabase();
  const { error } = await sb.storage.from("product-images").upload(path, blob, { contentType: "image/jpeg", upsert: false });
  if (error) throw toAppError(error);
  return sb.storage.from("product-images").getPublicUrl(path).data.publicUrl;
}
