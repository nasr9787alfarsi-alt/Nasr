# The Distance: build source (v5, PDO corporate palette)

| File | What it does |
|---|---|
| `script.js` | The spoken script (32 slides). `[CLICK]` cues match the deck's click animations one for one. |
| `lib.js` | Shared helpers: chapter palettes, Morph names (`!!name`), logo placement, chrome (progress bar, Mission Map link). |
| `deck.js`, `deck2.js` | Generate slides 1–11 and 12–32 with pptxgenjs. |
| `postprocess.py` | Adds the native animations (entrance, exit, wheel, spin, fly-in with rotation, motion paths), Morph transitions with Fade fallback, embedded sound effects, glow, gradient text and 3D tilt. It also removes duplicate media. |
| `gen_assets.py` | Builds the backgrounds, gradient blobs, swooshes, radar ring and sweep, shattered title shards and platforms with Pillow and numpy. |
| `split.py`, `rparts.py` | Blender (bpy) scripts. They split the CC BY-SA F-35B model into 10 parts and render each part for the exploded assembly. |
| `thumbs.sh` | Pass 1: builds the deck, then renders each chapter's opening slide into the Mission Map panel images. |
| `script_docx.js` | Builds the presenter script .docx. |
| `build.sh` | Runs the build, the post-processing and the preview render. |

The binary inputs are not stored in the repository: the photos, the 3D model, the renders, the sounds and the logo PNGs from the company template.

v5 adds `optimise.py` (resizes assets for an Outlook-sized file) and `process_renders.py` (crops the Blender renders). `rparts.py` now uses neutral studio lighting. `thumbs.sh` is gone: Mission Map panels now reuse each chapter's own background picture, so no snapshot images are made.
