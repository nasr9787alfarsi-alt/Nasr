# Harweel animated short (English)

- `SCREENPLAY.md`: fact sheet, full English screenplay, shot plan, design notes and honest production status.
- `harweel_film_1080x1920.mp4`: the rendered film (9:16, 1080×1920, 30 fps).
- `pipeline/`: scripts that rebuild the film (voices → rigs → Blender plates → compositing → score/mix).

Rebuild order (paths are working folders):

```
python3 pipeline/voices.py VOICES WORK
python3 pipeline/upscale.py ... ; PDO_LOGO_SRC=official_logo.jpg python3 pipeline/rig.py RIG
RIG_OUT=RIG/out python3 pipeline/scene3d.py PLATES <shot>      # per shot
python3 pipeline/audio.py WORK WORK/mix.wav
python3 pipeline/comp.py WORK PLATES RIG/out GEO out.mp4
ffmpeg -i out.mp4 -i WORK/mix.wav -c:v copy -c:a aac -b:a 256k -shortest harweel_film_1080x1920.mp4
```
