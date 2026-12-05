"use client";
import clsx from "clsx";
import { useEffect, useRef, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, ImagePlus, Loader2, RotateCw, Star, Trash2, X } from "lucide-react";
import { toast } from "sonner";
import { getSupabase } from "@/lib/supabase/client";
import { useAuth } from "@/lib/auth";
import { deleteProductPhoto, dismissUpload, onPhotoUploaded, queuePhotoUploads, reorderProductPhotos, retryUpload, useUploadJobs } from "@/lib/images";
import { ProductImage } from "./ProductImage";

export interface ProductPhoto { id: string; path: string; thumb_path: string; view_label: string | null; sort_order: number; status: "pending" | "ready" | "failed"; error: string | null }

export const VIEW_LABELS = ["front", "side", "top", "label / nameplate", "back", "installed"];

export function useProductPhotos(productId: string | undefined) {
  const qc = useQueryClient();
  useEffect(() => onPhotoUploaded((pid) => { if (pid === productId) qc.invalidateQueries({ queryKey: ["photos", pid] }); }), [productId, qc]);
  return useQuery({
    queryKey: ["photos", productId],
    enabled: !!productId,
    queryFn: async () => {
      const { data, error } = await getSupabase().from("product_images").select("id, path, thumb_path, view_label, sort_order, status, error")
        .eq("product_id", productId!).order("sort_order").order("created_at");
      if (error) throw error;
      return data as ProductPhoto[];
    },
    // While photos are being indexed, check again now and then.
    refetchInterval: (q) => ((q.state.data as ProductPhoto[] | undefined)?.some((p) => p.status === "pending") ? 5000 : false),
  });
}

/** Pick photos from camera or gallery (several at once). */
export function PhotoPickButtons({ onFiles, disabled, compact }: { onFiles: (files: File[]) => void; disabled?: boolean; compact?: boolean }) {
  const cam = useRef<HTMLInputElement>(null);
  const gal = useRef<HTMLInputElement>(null);
  const pick = (e: React.ChangeEvent<HTMLInputElement>) => { const f = [...(e.target.files ?? [])]; e.target.value = ""; if (f.length) onFiles(f); };
  const cls = "inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold hover:bg-slate-50";
  return (
    <div className="flex flex-wrap gap-2">
      <button type="button" className={cls} disabled={disabled} onClick={() => cam.current?.click()}><Camera className="size-4" /> {compact ? "Camera" : "Take photo"}</button>
      <button type="button" className={cls} disabled={disabled} onClick={() => gal.current?.click()}><ImagePlus className="size-4" /> {compact ? "Gallery" : "From gallery"}</button>
      <input ref={cam} type="file" accept="image/jpeg,image/png,image/webp,image/*" capture="environment" className="hidden" onChange={pick} aria-label="Take photo" />
      <input ref={gal} type="file" accept="image/jpeg,image/png,image/webp,image/*" multiple className="hidden" onChange={pick} aria-label="Choose photos" />
    </div>
  );
}

const STATUS_TEXT = { pending: "Indexing…", ready: "Searchable", failed: "Not searchable" } as const;

/** Reference photos of a product: view for everyone, manage with products.edit. */
export function ProductPhotos({ productId, productName }: { productId: string; productName: string }) {
  const { allowed } = useAuth();
  const canEdit = allowed("products.edit");
  const qc = useQueryClient();
  const { data: photos = [], isLoading } = useProductPhotos(productId);
  const uploads = useUploadJobs(productId).filter((j) => j.state !== "done");
  const [label, setLabel] = useState("");
  const [busy, setBusy] = useState<string | null>(null);
  const [view, setView] = useState<ProductPhoto | null>(null);
  const refresh = () => { qc.invalidateQueries({ queryKey: ["photos", productId] }); qc.invalidateQueries({ queryKey: ["product", productId] }); qc.invalidateQueries({ queryKey: ["products"] }); };
  useEffect(() => onPhotoUploaded((pid) => { if (pid === productId) refresh(); }), [productId]); // eslint-disable-line react-hooks/exhaustive-deps

  function add(files: File[]) {
    queuePhotoUploads(productId, files.map((file) => ({ file, preview: URL.createObjectURL(file), label: label || undefined })));
  }
  async function remove(p: ProductPhoto) {
    if (!confirm("Delete this photo?")) return;
    setBusy(p.id);
    try { await deleteProductPhoto(productId, p.id); refresh(); toast.success("Photo deleted"); }
    catch (e) { toast.error((e as Error).message); }
    finally { setBusy(null); }
  }
  async function makeCover(p: ProductPhoto) {
    setBusy(p.id);
    try { await reorderProductPhotos(productId, [p.id, ...photos.filter((x) => x.id !== p.id).map((x) => x.id)]); refresh(); }
    catch (e) { toast.error((e as Error).message); }
    finally { setBusy(null); }
  }

  return (
    <div>
      {isLoading ? <Loader2 className="size-5 animate-spin text-slate-400" /> : photos.length === 0 && uploads.length === 0 ? (
        <p className="text-sm text-slate-500">No reference photos yet.{canEdit ? " Add 2–5 photos from different angles (front, side, label) so technicians can find this item by photo." : ""}</p>
      ) : (
        <ul className="grid grid-cols-3 gap-2 sm:grid-cols-4 lg:grid-cols-6">
          {photos.map((p, i) => (
            <li key={p.id} className="relative">
              <button type="button" className="block w-full" onClick={() => setView(p)} aria-label={`Open photo ${i + 1}`}>
                <ProductImage src={p.thumb_path} alt={`${productName} – ${p.view_label ?? `photo ${i + 1}`}`} className="aspect-square w-full" />
              </button>
              <div className="mt-1 flex items-center justify-between gap-1 text-[11px] leading-tight">
                <span className={clsx("truncate", p.status === "ready" ? "text-emerald-700" : p.status === "failed" ? "text-red-600" : "text-amber-700")} title={p.error ?? undefined}>
                  {i === 0 ? "Cover · " : ""}{p.view_label ?? STATUS_TEXT[p.status]}
                </span>
                {canEdit && (
                  <span className="flex shrink-0 gap-0.5">
                    {i > 0 && <button type="button" className="rounded p-1 text-slate-500 hover:bg-slate-100" onClick={() => makeCover(p)} disabled={busy === p.id} aria-label="Make cover photo"><Star className="size-3.5" /></button>}
                    <button type="button" className="rounded p-1 text-red-600 hover:bg-red-50" onClick={() => remove(p)} disabled={busy === p.id} aria-label="Delete photo"><Trash2 className="size-3.5" /></button>
                  </span>
                )}
              </div>
            </li>
          ))}
          {uploads.map((j) => (
            <li key={j.id} className="relative">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={j.preview} alt="Uploading" className="aspect-square w-full rounded-xl object-cover opacity-60" />
              <div className="mt-1 flex items-center justify-between text-[11px]">
                {j.state === "error" ? (
                  <>
                    <span className="truncate text-red-600" title={j.error}>Upload failed</span>
                    <span className="flex gap-0.5">
                      <button type="button" className="rounded p-1 hover:bg-slate-100" onClick={() => retryUpload(j.id)} aria-label="Retry upload"><RotateCw className="size-3.5" /></button>
                      <button type="button" className="rounded p-1 hover:bg-slate-100" onClick={() => dismissUpload(j.id)} aria-label="Discard"><X className="size-3.5" /></button>
                    </span>
                  </>
                ) : <span className="text-slate-500">{j.state === "uploading" ? "Uploading…" : "Waiting…"}</span>}
              </div>
            </li>
          ))}
        </ul>
      )}
      {canEdit && (
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <PhotoPickButtons onFiles={add} />
          <select value={label} onChange={(e) => setLabel(e.target.value)} className="h-9 rounded-lg border border-slate-300 bg-white px-2 text-sm" aria-label="Photo angle">
            <option value="">Angle (optional)</option>
            {VIEW_LABELS.map((l) => <option key={l} value={l}>{l}</option>)}
          </select>
        </div>
      )}
      {view && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4" onClick={() => setView(null)} role="dialog" aria-label="Photo">
          <ProductImage src={view.path} alt={productName} className="max-h-[85vh] max-w-full object-contain" />
          <button type="button" className="absolute right-4 top-4 rounded-full bg-white/90 p-2" aria-label="Close"><X className="size-5" /></button>
        </div>
      )}
    </div>
  );
}

/** Create-product form: photos are chosen now, uploaded in the background after the product exists. */
export function PendingPhotos({ files, onChange }: { files: { file: File; preview: string }[]; onChange: (f: { file: File; preview: string }[]) => void }) {
  return (
    <div>
      {files.length > 0 && (
        <ul className="mb-2 grid grid-cols-4 gap-2">
          {files.map((f, i) => (
            <li key={f.preview} className="relative">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={f.preview} alt={`New photo ${i + 1}`} className="aspect-square w-full rounded-xl object-cover" />
              <button type="button" className="absolute right-1 top-1 rounded-full bg-white/90 p-1" aria-label="Remove photo"
                onClick={() => { URL.revokeObjectURL(f.preview); onChange(files.filter((x) => x !== f)); }}><X className="size-3.5" /></button>
            </li>
          ))}
        </ul>
      )}
      <PhotoPickButtons compact onFiles={(fs) => onChange([...files, ...fs.slice(0, 12 - files.length).map((file) => ({ file, preview: URL.createObjectURL(file) }))])} />
      <p className="mt-1 text-xs text-slate-500">Several angles help photo search. Photos upload in the background after saving.</p>
    </div>
  );
}
