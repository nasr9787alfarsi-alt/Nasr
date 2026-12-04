"use client";
import clsx from "clsx";
import { useCallback, useEffect, useRef, useState } from "react";
import { Camera, ImageUp, RefreshCw, SwitchCamera, Volume2, VolumeX, Zap, ZapOff } from "lucide-react";
import { createEngine, decodeImageFile, isLinear, preloadDecoder, toDetection, type Detection, type Engine } from "@/lib/barcode";

export interface BarcodeScannerProps {
  onDetected: (d: Detection) => void;
  /** Stop decoding (camera stays on for an instant resume). */
  paused?: boolean;
  /**
   * Quick-scan mode: the same code is only accepted again after it has left
   * the camera view, so holding the camera on one item never double counts.
   */
  continuous?: boolean;
  className?: string;
  hint?: string;
}

type ErrKind = "insecure" | "denied" | "nocamera" | "inuse" | "other";
const CONFIRM_WINDOW_MS = 1500;  // 1D codes must be read twice within this window
const ABSENT_MS = 1200;          // continuous mode: code must disappear this long before re-scan
const SINGLE_COOLDOWN_MS = 1500; // single mode: ignore the same code right after resume

// ------------------------------------------------------------ feedback ------
let audioCtx: AudioContext | null = null;
function unlockAudio() {
  try {
    const AC = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    if (!AC) return;
    audioCtx ??= new AC();
    if (audioCtx.state === "suspended") audioCtx.resume();
  } catch { /* ignore */ }
}
function beep() {
  if (localStorage.getItem("scanner.sound") === "off" || !audioCtx) return;
  try {
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = "square"; o.frequency.value = 1760;
    g.gain.setValueAtTime(0.0001, audioCtx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.18, audioCtx.currentTime + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.12);
    o.connect(g).connect(audioCtx.destination);
    o.start(); o.stop(audioCtx.currentTime + 0.13);
  } catch { /* ignore */ }
}
function vibrate() {
  try { navigator.vibrate?.(70); } catch { /* iOS: not supported */ }
}

// -------------------------------------------------------------- camera ------
interface TrackCaps { torch?: boolean; zoom?: { min: number; max: number; step: number }; focusMode?: string[] }

export function BarcodeScanner({ onDetected, paused = false, continuous = false, className, hint }: BarcodeScannerProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const boxRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const engineRef = useRef<Engine | null>(null);
  const runningRef = useRef(false);
  const pausedRef = useRef(paused);
  const onDetectedRef = useRef(onDetected);
  const candidateRef = useRef<{ code: string; at: number } | null>(null);
  const lastRef = useRef<{ code: string; seenAt: number; emittedAt: number } | null>(null);
  const frameRef = useRef(0);

  const [state, setState] = useState<"starting" | "running" | "error">("starting");
  const [err, setErr] = useState<{ kind: ErrKind; message: string } | null>(null);
  const [caps, setCaps] = useState<TrackCaps>({});
  const [torch, setTorch] = useState(false);
  const [zoom, setZoom] = useState<number | null>(null);
  const [devices, setDevices] = useState<MediaDeviceInfo[]>([]);
  const [deviceId, setDeviceId] = useState<string | null | undefined>(undefined);
  const [flash, setFlash] = useState(0);
  const [sound, setSound] = useState(true);
  const [engineName, setEngineName] = useState<string>("");
  const [photoBusy, setPhotoBusy] = useState(false);
  const [photoMsg, setPhotoMsg] = useState<string | null>(null);

  useEffect(() => { onDetectedRef.current = onDetected; }, [onDetected]);
  useEffect(() => {
    pausedRef.current = paused;
    if (!paused) candidateRef.current = null;
  }, [paused]);
  useEffect(() => {
    setSound(localStorage.getItem("scanner.sound") !== "off");
    setDeviceId(localStorage.getItem("scanner.deviceId"));
    preloadDecoder();
    const unlock = () => unlockAudio();
    window.addEventListener("pointerdown", unlock, { once: true });
    unlockAudio();
    return () => window.removeEventListener("pointerdown", unlock);
  }, []);

  const emit = useCallback((d: Detection) => {
    const now = performance.now();
    lastRef.current = { code: d.normalized, seenAt: now, emittedAt: now };
    candidateRef.current = null;
    beep(); vibrate(); setFlash((f) => f + 1);
    onDetectedRef.current(d);
  }, []);

  /** Decide whether a validated read should be emitted. */
  const handleRead = useCallback((d: Detection) => {
    const now = performance.now();
    const last = lastRef.current;
    if (last && last.code === d.normalized) {
      const gone = now - last.seenAt > ABSENT_MS;
      last.seenAt = now;
      if (continuous && !gone) return;
      if (!continuous && now - last.emittedAt < SINGLE_COOLDOWN_MS) return;
    }
    // Two consistent reads for linear codes guard against rare mis-decodes.
    if (isLinear(d.format)) {
      const c = candidateRef.current;
      if (!c || c.code !== d.normalized || now - c.at > CONFIRM_WINDOW_MS) {
        candidateRef.current = { code: d.normalized, at: now };
        return;
      }
    }
    emit(d);
  }, [continuous, emit]);

  // Map the on-screen scan box to video pixel coordinates (object-fit: cover).
  const grabFrame = useCallback((full: boolean): HTMLCanvasElement | null => {
    const video = videoRef.current, box = boxRef.current;
    if (!video || !box || video.readyState < 2 || !video.videoWidth) return null;
    const vw = video.videoWidth, vh = video.videoHeight;
    let sx = 0, sy = 0, sw = vw, sh = vh;
    if (!full) {
      const vr = video.getBoundingClientRect(), br = box.getBoundingClientRect();
      const scale = Math.max(vr.width / vw, vr.height / vh);
      const offX = (vr.width - vw * scale) / 2, offY = (vr.height - vh * scale) / 2;
      const mx = br.width * 0.12, my = br.height * 0.25; // tolerance margin
      sx = Math.max(0, (br.left - vr.left - mx - offX) / scale);
      sy = Math.max(0, (br.top - vr.top - my - offY) / scale);
      sw = Math.min(vw - sx, (br.width + 2 * mx) / scale);
      sh = Math.min(vh - sy, (br.height + 2 * my) / scale);
    }
    const maxW = 1280;
    const k = Math.min(1, maxW / sw);
    const canvas = (canvasRef.current ??= document.createElement("canvas"));
    canvas.width = Math.max(1, Math.round(sw * k));
    canvas.height = Math.max(1, Math.round(sh * k));
    const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
    ctx.drawImage(video, sx, sy, sw, sh, 0, 0, canvas.width, canvas.height);
    return canvas;
  }, []);

  const loop = useCallback(async () => {
    while (runningRef.current) {
      const engine = engineRef.current;
      if (!engine || pausedRef.current || document.hidden) {
        await new Promise((r) => setTimeout(r, 120));
        continue;
      }
      frameRef.current++;
      // Mostly scan the box (fast, accurate); every 6th frame scan the full view.
      const canvas = grabFrame(frameRef.current % 6 === 0);
      if (!canvas) { await new Promise((r) => setTimeout(r, 80)); continue; }
      try {
        const results = await engine.detect(canvas);
        if (!pausedRef.current) {
          for (const r of results) {
            const d = toDetection(r);
            if (d) { handleRead(d); break; }
          }
        }
      } catch {
        /* a single bad frame — keep going */
      }
      await new Promise((r) => setTimeout(r, engine.name === "native" ? 40 : 15));
    }
  }, [grabFrame, handleRead]);

  const stop = useCallback(() => {
    runningRef.current = false;
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    if (videoRef.current) videoRef.current.srcObject = null;
  }, []);

  const start = useCallback(async (wantedDevice: string | null) => {
    stop();
    setState("starting"); setErr(null); setTorch(false);
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
      setErr({ kind: "insecure", message: "The camera only works over HTTPS (or on localhost). Open the app with an https:// address." });
      setState("error");
      return;
    }
    const enginePromise = createEngine().then((e) => { engineRef.current = e; setEngineName(e.name === "native" ? "Native" : "ZXing"); });
    try {
      const video: MediaTrackConstraints = {
        width: { ideal: 1920 }, height: { ideal: 1080 },
        ...(wantedDevice ? { deviceId: { exact: wantedDevice } } : { facingMode: { ideal: "environment" } }),
      };
      let stream: MediaStream;
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video, audio: false });
      } catch (e) {
        if (wantedDevice && (e as Error).name === "OverconstrainedError") {
          localStorage.removeItem("scanner.deviceId");
          stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" } }, audio: false });
        } else throw e;
      }
      streamRef.current = stream;
      const el = videoRef.current!;
      el.srcObject = stream;
      el.setAttribute("playsinline", "true");
      el.muted = true;
      await el.play().catch(() => {});

      const track = stream.getVideoTracks()[0];
      const c = (track.getCapabilities?.() ?? {}) as TrackCaps & MediaTrackCapabilities;
      const next: TrackCaps = {};
      if (c.torch) next.torch = true;
      if (c.zoom && c.zoom.max > c.zoom.min) next.zoom = { min: c.zoom.min, max: c.zoom.max, step: c.zoom.step || 0.1 };
      if (Array.isArray(c.focusMode) && c.focusMode.includes("continuous")) {
        await track.applyConstraints({ advanced: [{ focusMode: "continuous" } as MediaTrackConstraintSet] }).catch(() => {});
      }
      setCaps(next);
      const settings = track.getSettings() as MediaTrackSettings & { zoom?: number };
      setZoom(settings.zoom ?? null);

      const list = (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === "videoinput");
      setDevices(list);

      await enginePromise;
      runningRef.current = true;
      setState("running");
      loop();
    } catch (e) {
      const name = (e as Error).name;
      const kind: ErrKind = name === "NotAllowedError" || name === "SecurityError" ? "denied"
        : name === "NotFoundError" || name === "OverconstrainedError" ? "nocamera"
        : name === "NotReadableError" ? "inuse" : "other";
      const message = {
        denied: "Camera permission was denied. Allow camera access for this site in your browser settings (iPhone: Settings → Safari → Camera → Allow), then tap Retry.",
        nocamera: "No camera was found on this device. Use manual entry below.",
        inuse: "The camera is being used by another app. Close it and tap Retry.",
        insecure: "",
        other: `Could not start the camera (${(e as Error).message || name}).`,
      }[kind];
      setErr({ kind, message });
      setState("error");
      enginePromise.catch(() => {});
    }
  }, [stop, loop]);

  useEffect(() => {
    if (deviceId === undefined) return;
    start(deviceId ?? null);
    return () => stop();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [deviceId]);

  // Release the camera when the app goes to background, resume when back.
  useEffect(() => {
    const onVis = () => {
      if (document.hidden) stop();
      else if (!streamRef.current && deviceId !== undefined) start(deviceId);
    };
    document.addEventListener("visibilitychange", onVis);
    return () => document.removeEventListener("visibilitychange", onVis);
  }, [start, stop, deviceId]);

  const toggleTorch = async () => {
    const track = streamRef.current?.getVideoTracks()[0];
    if (!track) return;
    const v = !torch;
    await track.applyConstraints({ advanced: [{ torch: v } as MediaTrackConstraintSet] }).then(() => setTorch(v)).catch(() => {});
  };
  const applyZoom = async (z: number) => {
    setZoom(z);
    const track = streamRef.current?.getVideoTracks()[0];
    await track?.applyConstraints({ advanced: [{ zoom: z } as MediaTrackConstraintSet] }).catch(() => {});
  };
  const switchCamera = () => {
    if (devices.length < 2) return;
    const currentId = streamRef.current?.getVideoTracks()[0]?.getSettings().deviceId;
    const idx = devices.findIndex((d) => d.deviceId === currentId);
    const next = devices[(idx + 1) % devices.length];
    localStorage.setItem("scanner.deviceId", next.deviceId);
    setDeviceId(next.deviceId);
  };
  const toggleSound = () => {
    const v = !sound; setSound(v);
    localStorage.setItem("scanner.sound", v ? "on" : "off");
    if (v) { unlockAudio(); beep(); }
  };
  const onPhoto = async (file: File | undefined) => {
    if (!file) return;
    setPhotoBusy(true); setPhotoMsg(null);
    try {
      const d = await decodeImageFile(file);
      if (d) emit(d);
      else setPhotoMsg("No barcode found in the photo. Get closer and keep it sharp.");
    } catch {
      setPhotoMsg("Could not read that photo.");
    } finally {
      setPhotoBusy(false);
    }
  };

  return (
    <div className={clsx("relative overflow-hidden bg-black", className)} onPointerDown={unlockAudio}>
      <video ref={videoRef} className="absolute inset-0 h-full w-full object-cover" playsInline muted autoPlay aria-label="Camera preview" />

      {/* Scan window */}
      <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
        <div ref={boxRef} className={clsx("relative h-[38%] max-h-64 w-[82%] max-w-xl rounded-2xl transition-colors",
          paused ? "border-2 border-emerald-400" : "border-2 border-white/80")}
          style={{ boxShadow: "0 0 0 9999px rgba(0,0,0,0.5)" }}>
          {["left-0 top-0 border-l-4 border-t-4 rounded-tl-2xl", "right-0 top-0 border-r-4 border-t-4 rounded-tr-2xl",
            "left-0 bottom-0 border-l-4 border-b-4 rounded-bl-2xl", "right-0 bottom-0 border-r-4 border-b-4 rounded-br-2xl"].map((c) => (
            <span key={c} className={clsx("absolute size-8 -m-0.5", paused ? "border-emerald-400" : "border-brand-500", c)} />
          ))}
          {state === "running" && !paused && <span className="scanline absolute left-3 right-3 h-0.5 rounded bg-red-500 shadow-[0_0_8px_2px_rgba(239,68,68,.6)]" />}
          {flash > 0 && <span key={flash} className="flash absolute inset-0 rounded-2xl bg-emerald-400" />}
        </div>
      </div>

      {!paused && (
        <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent px-4 pb-14 pt-10 text-center text-sm font-medium text-white">
          {state === "starting" ? "Starting camera…" : hint ?? "Point camera at barcode"}
        </div>
      )}

      {/* Controls */}
      <div className="absolute right-3 top-3 flex flex-col gap-2">
        {caps.torch && (
          <button onClick={toggleTorch} className="rounded-full bg-black/50 p-3 text-white backdrop-blur" aria-label="Toggle flashlight">
            {torch ? <Zap className="size-5 text-yellow-300" /> : <ZapOff className="size-5" />}
          </button>
        )}
        {devices.length > 1 && (
          <button onClick={switchCamera} className="rounded-full bg-black/50 p-3 text-white backdrop-blur" aria-label="Switch camera">
            <SwitchCamera className="size-5" />
          </button>
        )}
        <button onClick={toggleSound} className="rounded-full bg-black/50 p-3 text-white backdrop-blur" aria-label="Toggle sound">
          {sound ? <Volume2 className="size-5" /> : <VolumeX className="size-5" />}
        </button>
        <label className="cursor-pointer rounded-full bg-black/50 p-3 text-white backdrop-blur" aria-label="Scan from photo" title="Scan from photo">
          <ImageUp className="size-5" />
          <input type="file" accept="image/*" capture="environment" className="hidden" onChange={(e) => { onPhoto(e.target.files?.[0]); e.target.value = ""; }} />
        </label>
      </div>

      {caps.zoom && zoom !== null && state === "running" && (
        <div className="absolute inset-x-6 bottom-4 flex items-center gap-3 text-xs font-semibold text-white">
          <span>{caps.zoom.min}×</span>
          <input type="range" min={caps.zoom.min} max={Math.min(caps.zoom.max, 8)} step={caps.zoom.step} value={zoom}
            onChange={(e) => applyZoom(Number(e.target.value))} className="flex-1 accent-white" aria-label="Zoom" />
          <span>{zoom.toFixed(1)}×</span>
        </div>
      )}

      {engineName && state === "running" && (
        <span className="absolute left-3 top-3 rounded-full bg-black/40 px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-white/80">{engineName}</span>
      )}

      {(photoBusy || photoMsg) && (
        <div className="absolute inset-x-4 top-16 rounded-xl bg-black/70 p-3 text-center text-sm text-white">
          {photoBusy ? "Reading photo…" : photoMsg}
        </div>
      )}

      {state === "error" && err && (
        <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 bg-slate-900 p-6 text-center text-white">
          <Camera className="size-12 text-slate-400" />
          <p className="max-w-sm text-sm leading-relaxed">{err.message}</p>
          {err.kind !== "insecure" && err.kind !== "nocamera" && (
            <button onClick={() => start(deviceId ?? null)} className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-3 font-semibold text-slate-900">
              <RefreshCw className="size-4" /> Retry
            </button>
          )}
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-white/40 px-4 py-3 text-sm font-semibold">
            <ImageUp className="size-4" /> Scan from a photo instead
            <input type="file" accept="image/*" capture="environment" className="hidden" onChange={(e) => { onPhoto(e.target.files?.[0]); e.target.value = ""; }} />
          </label>
        </div>
      )}
    </div>
  );
}
