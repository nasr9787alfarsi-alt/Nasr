# Build source (v2, "Low Observable")
- `render.py`: Blender (bpy) render script for the 3D model (`python3 render.py '<json args>'`).
- `deck.js`: pptxgenjs generator. It expects an `assets/` folder with the renders, the graded photos and the untouched logo files (`logo_image9.png` and `logo_image10.png`, copied byte-for-byte from the company template).
- `postprocess.py`: adds the native animations, Morph and fade transitions, and the title placeholders.
- `script.js` / `script_docx.js`: the speaker script and the Word document generator.
