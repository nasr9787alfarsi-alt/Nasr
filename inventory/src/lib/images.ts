"use client";
import { useEffect, useState, useSyncExternalStore } from "react";

/** Resize + compress a photo on the device before upload (saves mobile data).
 *  Re-drawing through a canvas also drops the photo's EXIF/GPS metadata
 *  before it leaves the phone (the server strips it again regardless). */
export async function compressImage(file: Blob, maxSide = 1600, quality = 0.85): Promise<Blob> {
  const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" } as ImageBitmapOptions).catch(() => createImageBitmap(file));
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d")!.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close?.();
  return await new Promise<Blob>((resolve, reject) =>
    canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("Image compression failed"))), "image/jpeg", quality));
}

async function apiError(res: Response) {
  const body = await res.json().catch(() => null);
  return new Error(body?.error ?? (res.status === 413 ? "Photo is too large." : `Request failed (${res.status})`));
}

// ---------------------------------------------------------------------------
// Signed photo URLs. Photos live in a private bucket; the app server signs
// short-lived links (default 10 min) only for photos this user may see.
// Requests made in the same moment are batched into one call.
// ---------------------------------------------------------------------------
const cache = new Map<string, { url: string; until: number }>();
let queue = new Map<string, ((url: string | null) => void)[]>();
let timer: ReturnType<typeof setTimeout> | null = null;

async function flush() {
  timer = null;
  const batch = queue;
  queue = new Map();
  const paths = [...batch.keys()];
  let urls: Record<string, string> = {};
  let ttl = 600;
  try {
    const res = await fetch("/api/images/sign", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ paths }) });
    if (res.ok) ({ urls, expires_in: ttl } = await res.json());
  } catch { /* offline: placeholders */ }
  const until = Date.now() + Math.max(30, ttl - 60) * 1000;
  for (const p of paths) {
    const url = urls[p] ?? null;
    if (url) cache.set(p, { url, until });
    for (const cb of batch.get(p) ?? []) cb(url);
  }
}

export function isStoragePath(src: string | null | undefined): src is string {
  return !!src && /^(products|reviews)\//.test(src);
}

export function signedUrl(path: string): Promise<string | null> {
  const hit = cache.get(path);
  if (hit && hit.until > Date.now()) return Promise.resolve(hit.url);
  return new Promise((resolve) => {
    const list = queue.get(path) ?? [];
    list.push(resolve);
    queue.set(path, list);
    if (!timer) timer = setTimeout(flush, 15);
  });
}

/** Path in storage -> displayable URL (legacy absolute URLs pass through). */
export function useImageSrc(src: string | null | undefined): string | null {
  const direct = src && !isStoragePath(src) ? src : null;
  const cached = isStoragePath(src) ? cache.get(src) : undefined;
  const [url, setUrl] = useState<string | null>(cached && cached.until > Date.now() ? cached.url : null);
  useEffect(() => {
    if (!isStoragePath(src)) return;
    let alive = true;
    signedUrl(src).then((u) => { if (alive) setUrl(u); });
    // refresh shortly before the link expires (long-open pages)
    const t = setInterval(() => signedUrl(src).then((u) => { if (alive && u) setUrl(u); }), 5 * 60_000);
    return () => { alive = false; clearInterval(t); };
  }, [src]);
  return direct ?? url;
}

export function clearImageCache() { cache.clear(); }

// ---------------------------------------------------------------------------
// Background upload queue for reference photos (product create / edit).
// Uploads run one at a time so they never compete with stock operations, and
// the user can keep working (or leave the page) while they finish.
// ---------------------------------------------------------------------------
export interface UploadJob { id: string; productId: string; name: string; state: "waiting" | "uploading" | "done" | "error"; error?: string; preview: string; file: Blob; label?: string }
let jobs: UploadJob[] = [];
const listeners = new Set<() => void>();
const emit = () => { jobs = [...jobs]; listeners.forEach((l) => l()); };
let running = false;
const doneListeners = new Set<(productId: string) => void>();

export function onPhotoUploaded(cb: (productId: string) => void) { doneListeners.add(cb); return () => { doneListeners.delete(cb); }; }

async function pump() {
  if (running) return;
  running = true;
  try {
    for (;;) {
      const job = jobs.find((j) => j.state === "waiting");
      if (!job) break;
      job.state = "uploading"; emit();
      try {
        await uploadProductPhoto(job.productId, job.file, job.label);
        job.state = "done";
        doneListeners.forEach((cb) => cb(job.productId));
      } catch (e) {
        job.state = "error"; job.error = (e as Error).message;
      }
      emit();
    }
  } finally {
    running = false;
  }
}

export function queuePhotoUploads(productId: string, files: { file: Blob; preview: string; label?: string }[]) {
  for (const f of files) jobs.push({ id: crypto.randomUUID(), productId, name: "photo", state: "waiting", preview: f.preview, file: f.file, label: f.label });
  emit();
  void pump();
}
export function retryUpload(id: string) {
  const j = jobs.find((x) => x.id === id);
  if (j) { j.state = "waiting"; j.error = undefined; emit(); void pump(); }
}
export function dismissUpload(id: string) { jobs = jobs.filter((j) => j.id !== id); emit(); }
export function useUploadJobs(productId?: string) {
  const all = useSyncExternalStore((l) => { listeners.add(l); return () => { listeners.delete(l); }; }, () => jobs, () => jobs);
  return productId ? all.filter((j) => j.productId === productId) : all;
}
if (typeof window !== "undefined") window.addEventListener("online", () => { for (const j of jobs) if (j.state === "error") j.state = "waiting"; emit(); void pump(); });

/** Upload one reference photo now (already compressed or not). */
export async function uploadProductPhoto(productId: string, file: Blob, label?: string) {
  const small = file.size > 900_000 || file.type !== "image/jpeg" ? await compressImage(file) : file;
  const fd = new FormData();
  fd.append("photo", small, "photo.jpg");
  if (label) fd.append("view_label", label);
  const res = await fetch(`/api/products/${productId}/images`, { method: "POST", body: fd });
  if (!res.ok) throw await apiError(res);
  return (await res.json()).image;
}

export async function deleteProductPhoto(productId: string, imageId: string) {
  const res = await fetch(`/api/products/${productId}/images/${imageId}`, { method: "DELETE" });
  if (!res.ok) throw await apiError(res);
}

export async function reorderProductPhotos(productId: string, order: string[]) {
  const res = await fetch(`/api/products/${productId}/images`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ order }) });
  if (!res.ok) throw await apiError(res);
}

// ---------------------------------------------------------------------------
// Visual search
// ---------------------------------------------------------------------------
export type Band = "strong" | "possible" | "weak";
export interface VisionResult {
  product_id: string; similarity: number; band: Band; matched_images: number; image_url: string | null; image_thumb: string;
  name: string; part_number: string | null; sku: string | null; barcode: string | null; manufacturer: string | null; model: string | null;
  unit: string; cover_thumb: string | null; current_stock: number; active: boolean; stores: { store_id: string | null; store_name: string; quantity: number }[];
}
export interface VisionResponse { results: VisionResult[]; lookalike: boolean; best_band: Band; thresholds: { strong: number; possible: number }; timing_ms: { embed: number; total: number } }

export async function searchByPhoto(photo: Blob): Promise<VisionResponse> {
  const fd = new FormData();
  fd.append("photo", photo, "search.jpg");
  const res = await fetch("/api/vision/search", { method: "POST", body: fd });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const e = new Error(body?.error ?? `Search failed (${res.status})`) as Error & { code?: string };
    e.code = body?.code;
    throw e;
  }
  return res.json();
}

export async function sendForIdentification(photo: Blob, note: string, candidates: { product_id: string; similarity: number }[]) {
  const fd = new FormData();
  fd.append("photo", photo, "photo.jpg");
  fd.append("note", note);
  fd.append("candidates", JSON.stringify(candidates));
  const res = await fetch("/api/vision/review", { method: "POST", body: fd });
  if (!res.ok) throw await apiError(res);
  return res.json();
}

export async function closeIdentification(id: string, body: { action: "resolve" | "dismiss"; product_id?: string; add_as_reference?: boolean; note?: string }) {
  const res = await fetch(`/api/vision/review/${id}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!res.ok) throw await apiError(res);
  return res.json();
}
