"use client";
import clsx from "clsx";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { AlertTriangle, Camera, ChevronRight, ImagePlus, Inbox, Info, RefreshCw, Send, WifiOff } from "lucide-react";
import { toast } from "sonner";
import { Button, Card, PageHeader, Spinner, Textarea } from "@/components/ui";
import { useAuth } from "@/lib/auth";
import { compressImage, searchByPhoto, sendForIdentification, type Band, type VisionResponse, type VisionResult } from "@/lib/images";

const BAND: Record<Band, { label: string; cls: string }> = {
  strong: { label: "Strong match", cls: "bg-emerald-100 text-emerald-800 ring-emerald-300" },
  possible: { label: "Possible match", cls: "bg-amber-100 text-amber-900 ring-amber-300" },
  weak: { label: "Weak match", cls: "bg-slate-100 text-slate-700 ring-slate-300" },
};

export default function VisualSearchPage() {
  const { allowed } = useAuth();
  const cam = useRef<HTMLInputElement>(null);
  const gal = useRef<HTMLInputElement>(null);
  const [photo, setPhoto] = useState<{ blob: Blob; preview: string } | null>(null);
  const [res, setRes] = useState<VisionResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<{ message: string; code?: string } | null>(null);
  const [offline, setOffline] = useState(false);
  const [showSend, setShowSend] = useState(false);
  const [note, setNote] = useState("");
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);

  const run = useCallback(async (blob: Blob) => {
    setError(null); setRes(null); setSent(false); setShowSend(false);
    if (typeof navigator !== "undefined" && !navigator.onLine) { setOffline(true); return; }
    setOffline(false); setBusy(true);
    try {
      const r = await searchByPhoto(blob);
      setRes(r);
      if (r.best_band === "weak") setShowSend(true);
    } catch (e) {
      const err = e as Error & { code?: string };
      if (!navigator.onLine || err.message === "Failed to fetch") setOffline(true);
      else setError({ message: err.message, code: err.code });
    } finally {
      setBusy(false);
    }
  }, []);

  // Weak connection: the photo is kept and searched as soon as we are back online.
  useEffect(() => {
    if (!offline || !photo) return;
    const on = () => run(photo.blob);
    window.addEventListener("online", on);
    return () => window.removeEventListener("online", on);
  }, [offline, photo, run]);

  async function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    try {
      // ~800 px is plenty for matching and keeps the upload small on mobile data.
      const blob = await compressImage(file, 800, 0.85);
      if (photo) URL.revokeObjectURL(photo.preview);
      const p = { blob, preview: URL.createObjectURL(blob) };
      setPhoto(p);
      await run(blob);
    } catch {
      setError({ message: "Could not read this photo. Try another one." });
    }
  }

  async function send() {
    if (!photo) return;
    setSending(true);
    try {
      await sendForIdentification(photo.blob, note, (res?.results ?? []).slice(0, 5).map((r) => ({ product_id: r.product_id, similarity: r.similarity })));
      setSent(true); setShowSend(false); setNote("");
      toast.success("Photo sent. A storekeeper will identify it.");
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader title="Search by photo" subtitle="Take a photo of a part to find similar products in stock"
        actions={<Link href="/visual-search/requests" className="inline-flex items-center gap-1 text-sm font-semibold text-brand-700"><Inbox className="size-4" /> {allowed("products.edit") ? "Photo requests" : "My requests"}</Link>} />

      <div className="mb-4 flex items-start gap-2 rounded-xl bg-sky-50 p-3 text-sm text-sky-900 ring-1 ring-sky-200">
        <Info className="mt-0.5 size-4 shrink-0" />
        <p>Photo search shows products that <b>look similar</b>. It is not proof of identity: similar parts often differ only in rating or part number. <b>Always check the part number on the label</b> before adding or removing stock.</p>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <Button size="xl" icon={<Camera className="size-6" />} onClick={() => cam.current?.click()} disabled={busy}>Take photo</Button>
        <Button size="xl" variant="secondary" icon={<ImagePlus className="size-6" />} onClick={() => gal.current?.click()} disabled={busy}>From gallery</Button>
        <input ref={cam} type="file" accept="image/*" capture="environment" className="hidden" onChange={onFile} aria-label="Take photo to search" />
        <input ref={gal} type="file" accept="image/*" className="hidden" onChange={onFile} aria-label="Choose photo to search" />
      </div>
      <p className="mt-2 text-xs text-slate-500">Tips: fill the frame with the part, plain background, good light, no flash glare. One part per photo.</p>

      {photo && (
        <div className="mt-4 flex items-center gap-3">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={photo.preview} alt="Your photo" className="size-24 rounded-xl object-cover ring-1 ring-slate-200" />
          <div className="text-sm text-slate-600">
            {busy ? <span className="inline-flex items-center gap-2"><Spinner className="size-4" /> Searching…</span>
              : res ? <span>{res.results.length ? `${res.results.length} similar product${res.results.length > 1 ? "s" : ""}` : "No similar products"} · {(res.timing_ms.total / 1000).toFixed(1)} s</span>
              : null}
            {!busy && <button type="button" className="ml-3 inline-flex items-center gap-1 font-semibold text-brand-700" onClick={() => run(photo.blob)}><RefreshCw className="size-3.5" /> Search again</button>}
          </div>
        </div>
      )}

      {offline && (
        <div className="mt-4 flex items-start gap-2 rounded-xl bg-amber-50 p-3 text-sm text-amber-900 ring-1 ring-amber-200">
          <WifiOff className="mt-0.5 size-4 shrink-0" />
          <p>No connection. Photo search needs the server. Your photo is kept and the search runs automatically when you are back online. Meanwhile you can scan the barcode or search by name — those work offline.</p>
        </div>
      )}
      {error && (
        <div className="mt-4 rounded-xl bg-red-50 p-3 text-sm text-red-800 ring-1 ring-red-200">
          {error.message}
          {error.code === "VISION_UNAVAILABLE" && <p className="mt-1 text-red-700">Ask the administrator to install the image-search model (see README).</p>}
        </div>
      )}

      {res && (
        <div className="mt-5 space-y-3">
          {res.results.length > 0 && res.best_band !== "weak" && res.lookalike && (
            <div className="flex items-start gap-2 rounded-xl bg-amber-50 p-3 text-sm font-semibold text-amber-900 ring-1 ring-amber-300">
              <AlertTriangle className="mt-0.5 size-4 shrink-0" />
              Several products look almost the same. Compare the part number and rating on the label.
            </div>
          )}
          {res.best_band === "weak" && (
            <div className="rounded-xl bg-slate-50 p-3 text-sm text-slate-700 ring-1 ring-slate-200">
              No reliable match. The item may have no reference photos yet, or the photo is unclear. Try another angle, or send the photo for identification.
            </div>
          )}
          {res.results.map((r, i) => <ResultCard key={r.product_id} r={r} first={i === 0} />)}

          <Card>
            {sent ? (
              <p className="text-sm text-emerald-700">Sent for identification. You can follow it under <Link className="font-semibold underline" href="/visual-search/requests">My requests</Link>.</p>
            ) : showSend ? (
              <div className="space-y-2">
                <p className="text-sm font-semibold">Send this photo to a storekeeper for identification</p>
                <Textarea value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} placeholder="Where did you find it? Any text on the label? (optional)" dir="auto" />
                <div className="flex gap-2">
                  <Button icon={<Send className="size-4" />} loading={sending} onClick={send}>Send photo</Button>
                  <Button variant="ghost" onClick={() => setShowSend(false)}>Cancel</Button>
                </div>
              </div>
            ) : (
              <button type="button" className="text-sm font-semibold text-brand-700" onClick={() => setShowSend(true)}>Not the right product? Send the photo for identification</button>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}

function ResultCard({ r, first }: { r: VisionResult; first: boolean }) {
  const b = BAND[r.band];
  return (
    <Link href={`/products/${r.product_id}`} className={clsx("block rounded-2xl border bg-white p-3 hover:border-brand-400", first && r.band === "strong" ? "border-emerald-300" : "border-slate-200")}>
      <div className="flex gap-3">
        {r.image_url
          // eslint-disable-next-line @next/next/no-img-element
          ? <img src={r.image_url} alt={`Reference photo of ${r.name}`} referrerPolicy="no-referrer" className="size-24 shrink-0 rounded-xl bg-slate-100 object-cover" />
          : <div className="size-24 shrink-0 rounded-xl bg-slate-100" />}
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className={clsx("rounded-full px-2 py-0.5 text-xs font-bold ring-1 ring-inset", b.cls)}>{b.label}</span>
            <span className="text-xs text-slate-500" title="Cosine similarity between the photos (visual estimate, not a probability)">similarity {r.similarity.toFixed(2)} (estimate)</span>
            {!r.active && <span className="text-xs font-semibold text-slate-500">Archived</span>}
          </div>
          <div className="mt-1 font-bold leading-tight" dir="auto">{r.name}</div>
          <div className="mt-0.5 text-sm">
            Part no.: <span className="font-mono font-bold">{r.part_number ?? "—"}</span>
            {r.sku && <span className="ml-2 text-slate-500">SKU <span className="font-mono">{r.sku}</span></span>}
          </div>
          {(r.manufacturer || r.model) && <div className="text-sm text-slate-600" dir="auto">{[r.manufacturer, r.model].filter(Boolean).join(" · ")}</div>}
          <div className="mt-1.5 flex flex-wrap gap-x-3 gap-y-0.5 text-sm">
            {r.stores.length === 0 ? <span className="text-slate-500">Out of stock</span> : r.stores.map((s) => (
              <span key={s.store_id ?? "none"}><span className="text-slate-500">{s.store_name}:</span> <b className="tabular">{s.quantity}</b> {r.unit}</span>
            ))}
          </div>
        </div>
        <ChevronRight className="size-5 shrink-0 self-center text-slate-400" />
      </div>
      <p className="mt-2 text-xs text-slate-500">Check the part number on the label before taking stock.</p>
    </Link>
  );
}
