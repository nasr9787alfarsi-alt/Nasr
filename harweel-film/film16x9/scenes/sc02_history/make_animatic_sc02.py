"""Scene 02 motion animatic: burn-ins + temp sound -> review MP4.

Inputs: Scene 01 lead-in frames (the approved scene, last 2 s, f241-f288), Scene 02 frames (f289-f768), Scene 02 temp
mix (sc02_audio.py), Scene 01 approved mix (sc01_mix.wav: its last 2 s go under the lead-in), narration cues (JSON
written by sc02_audio.py). Low-resolution renders are scaled 2x (Lanczos) to 1280x720 so the burn-ins stay legible.
Burn-ins: what this is (top left), shot / frame / film time (top right), TEMP narration as subtitles (top centre, in the
sky: final corrections, see SUB_TOP), the on-screen accuracy captions in the Scene 01 caption style (bottom left),
TEMP SOUND / TEMP VOICE (bottom right).
Usage: python3 make_animatic_sc02.py LEAD_DIR SC02_DIR SC02_WAV SC01_WAV CUES.json OUT.mp4
"""
import sys, os, json, subprocess, tempfile, shutil
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

lead_dir, sc02_dir, sc02_wav, sc01_wav, cues_json, out = sys.argv[1:7]
LEAD = list(range(241, 289))
SC02 = list(range(289, 769))
W, H = 1280, 720
FD = "/usr/share/fonts/opentype/inter/"
F_TAG = ImageFont.truetype(FD + "Inter-Medium.otf", 15)
F_SUB = ImageFont.truetype(FD + "Inter-Medium.otf", 22)
# (final corrections) the TEMP narration subtitles sit at the top, in the sky. Low in the frame they crossed the timeline
# line (it runs along the ground towards the camera in nearly every shot) and the foot of 1997; the sky above the years
# is empty in every shot that has narration (checked frame by frame against the projected years and line).
SUB_TOP = 52
F_CAP = ImageFont.truetype(FD + "Inter-Medium.otf", 17)
SHOTS = [(289, 360, "2A  The pulse stops on 1997"), (361, 504, "2B  1997: found, hidden"),
         (505, 537, "2C  Seven years along the seam"), (538, 660, "2D  2004: first oil, from Zalzala"),
         (661, 718, "2E  The road ahead"), (719, 768, "2F  The hourglass: down into the rock")]
# on-screen accuracy captions (frames): the cluster caption runs from the moment the outlines begin to draw (f540)
# until the last outline has left the frame (~f740), fading out by f748
# (final corrections) the cluster caption now appears with the field names (f572) and is gone before the crane up to the
# wide view (f660; it was f540-748): 3.6 s on screen, as long as Scene 01's captions, which are timed, not held while the
# illustration stays on screen. Before f572 and after f660 the timeline line runs through the lower-left corner where
# it sits (checked frame by frame against the projected line and years).
CAPS = [(300, 404, "Illustrative · not to scale"),
        (572, 660, "Illustrative · field shapes and positions not to scale")]
SUBS = {"L1": "In 1997, under these sands, Petroleum Development Oman found oil,\nhidden in an unusual way.",
        "L2": "In 2004, first oil came from the Zalzala field,\npart of the Harweel cluster."}
cues = json.load(open(cues_json))


def shadow_text(d, xy, s, f, anchor="la", fill=(255, 255, 255), alpha=235, spacing=6, align="left"):
    x, y = xy
    for dx, dy, a in ((1, 1, 150), (0, 0, alpha)):
        d.multiline_text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, a) if dx else fill + (a,), anchor=anchor,
                         spacing=spacing, align=align)


def fade(f, a, b, ramp=8):
    return max(0.0, min(1.0, (f - a) / ramp, (b - f) / ramp))


tmp = tempfile.mkdtemp(prefix="sc02anim_")
try:
    seq = LEAD + SC02
    for i, f in enumerate(seq):
        src = os.path.join(lead_dir if f < 289 else sc02_dir, f"f_{f:04d}.png")
        im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, W, 30], fill=(0, 0, 0, 110))
        if f < 289:
            left = "HARWEEL · SCENE 01 (approved) · lead-in, last 2 s · low resolution"
            shot = "Sc01  1D"
        else:
            left = "HARWEEL · SCENE 02 · CORRECTED ANIMATIC · rendered 640×360, 8 samples · NOT THE MASTER"
            shot = next(s for a, b, s in SHOTS if a <= f <= b)
        tfilm = (f - 1) / 24.0
        d.text((12, 8), left, font=F_TAG, fill=(255, 255, 255, 230))
        d.text((W - 12, 8), f"{shot}   ·   f{f:04d}   ·   0:{tfilm:04.1f}", font=F_TAG, fill=(255, 255, 255, 230), anchor="ra")
        for a, b, s in CAPS:
            k = fade(f, a, b)
            if k > 0:
                shadow_text(d, (43, H - 52), s, F_CAP, alpha=int(217 * k))
        for c in cues:
            a, b = c["start_frame"], c["end_frame"]
            k = fade(f, a - 2, b + 6, 4)
            if k > 0:
                shadow_text(d, (W // 2, SUB_TOP), SUBS[c["id"]], F_SUB, anchor="ma", alpha=int(240 * k), align="center")
        d.text((W - 12, H - 12), "TEMP SOUND · TEMP VOICE (synthetic placeholder)", font=F_TAG, fill=(255, 255, 255, 200), anchor="rd")
        Image.alpha_composite(im, ov).convert("RGB").save(os.path.join(tmp, f"a_{i + 1:04d}.png"))
    # audio: the last 2 s of the approved Scene 01 mix, then the Scene 02 temp mix
    a1, sr1 = sf.read(sc01_wav); a2, sr2 = sf.read(sc02_wav)
    assert sr1 == sr2 == 48000
    tail = a1[-int(len(LEAD) / 24.0 * sr1):]
    aud = np.concatenate([tail, a2[: int(len(SC02) / 24.0 * sr2)]])
    sf.write(os.path.join(tmp, "mix.wav"), aud.astype(np.float32), sr1, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tmp, "a_%04d.png"),
                    "-i", os.path.join(tmp, "mix.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", out], check=True)
finally:
    shutil.rmtree(tmp)
print("ANIMATIC", out, len(LEAD) + len(SC02), "frames")
