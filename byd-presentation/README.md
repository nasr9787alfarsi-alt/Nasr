# BYD: Build Your Dreams

A cinematic presentation about BYD, built on the official PDO template, for a PDO audience.

| File | What it is |
|---|---|
| `BYD_Build_Your_Dreams.pptx` | The editable deck: 14 presented slides plus a credits slide. Speaker notes are on every slide. |
| `BYD_Speaker_Script.docx` | Full speaking script, on-screen text, timing, animation and sound cues per slide, and the visual concept. |
| `BYD_Build_Your_Dreams_preview.pdf` | A static preview. Animations, video and sound only play in PowerPoint Slide Show. |
| `source/` | Build scripts, the 3D scene (three.js), the rendered Blade Battery video and the synthesized sound effects. |

**Presenting:** use PowerPoint 2019 or Microsoft 365 (for Morph). Everything is embedded, so it works offline. The talk runs 11–12 minutes.

**Rebuild:** `prep.py` makes the backgrounds and crops, `mklayout.py` adds the "Cinematic Dark" layout to the unpacked PDO template, `build.py` builds the deck, and `script_doc.py` builds the script document. Paths inside the scripts point to the original working folder.
