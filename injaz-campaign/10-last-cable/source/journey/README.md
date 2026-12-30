Continuous-journey revision of The Last Cable. Same story, layout and narration.
- `journey.py` one camera path and one cable motion shared by all scenes; `real.py` materials and light; `world.py`, `shots.py`, `anim3.py` the scenes.
- `lane.sh` draws the preview frames at 810x1440, named by film frame; `c6.py` writes the coil position for the logo; `edit4.py` assembles the film.
- `audio/sfx8.py`, `audio/mix8.py` effects and mix with softer music. Run: `mix8.py VOICE BUSDIR OUT.wav 1.12 .74 7`.
- `s5-plate.png` energy-scene text layer with a darker veil under the title; use it in place of the `s5.png` that `plates3.js` writes.
- Result: `journey-preview-30s.mp4`, 1080x1920, 24 fps, 48 kHz. 3D drawn at 810x1440. Preview, not the final render. No new outside assets.
- Final refinements, waiting for approval: `plates5.js` (larger small text, stronger contrast, logo cut out along its own ring), `edit5.py` (receiver label appears earlier), stronger green wavefronts in `anim3.py`. `plates5.js` replaces both `plates3.js` and `s5-plate.png`; run it from `source/look`.
