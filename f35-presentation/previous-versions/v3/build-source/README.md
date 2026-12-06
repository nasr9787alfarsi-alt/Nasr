# The Distance: build source

| File | What it does |
|---|---|
| `script.js` | The spoken script. Each slide carries its source trace (N = narration, V = on-screen graphic, P = presenter framing). |
| `deck.js` | Generates the deck with pptxgenjs. It covers the layout, the frame bar, the mission map, the chapter worlds and the animation plan. |
| `postprocess.py` | Adds the native PowerPoint animations (entrance, exit, motion path, spin) and the transitions (Morph with a Fade fallback). It also converts the title placeholders and removes duplicate media. |
| `script_docx.js` | Builds the presenter script .docx from `script.js` and the deck's transition data. |
| `assets.py` | Makes the textures, the toned archive prints, the chapter cover cards and the F-35 planform outline and facets (all with Pillow). |
| `render.py` | The Blender (bpy) script that renders the CC BY-SA F-35B model. |
| `build.sh` | Builds everything in order. |

The binary inputs are not stored in the repository: the downloaded photos, the 3D model and the logo PNGs from the company template.
