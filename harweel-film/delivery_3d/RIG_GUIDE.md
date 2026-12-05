# Harweel characters: rig guide

This guide covers the rigs built on the supplied final models (`Teacher_3D_Final.glb` and `Engineer_3D_Final.glb`).
The faces, proportions, clothing colours and overall look come from the supplied files and were not redesigned.
Everything below was added on top of them.

## Files

| Path | What it is |
|---|---|
| `Teacher_3D/Teacher.blend` | Rigged teacher, with the action library (open this one to animate) |
| `Teacher_3D/Teacher.fbx` | Skinned mesh, skeleton and all actions baked (for Maya, Unreal, Unity) |
| `Teacher_3D/Teacher.glb` | Skinned mesh, morph targets and all actions as glTF animations |
| `Engineer_3D/…` | The same set for the engineer |
| `*/Textures/` | The emblem image cut from the official logo file (also packed inside the .blend) |
| `*/Reference/` | Presentation renders: turnarounds, faces, expressions, hands and details |
| `*/Rig/` | This guide and the verification report |
| `Combined/Harweel_Characters_Combined.blend` | Both rigs in one scene, with lights and a camera |
| `Test_Video/lesson.blend` | The editable "A Lesson Begins" scene: set, animation and camera |

Everything was built from source with the scripts in `harweel-film/char3d/` (Blender 5.x Python), so each step can be repeated:
- `supplied.py`: imports the GLB upright.
- `prepare.py`: fixes colour encoding and materials, and places the official emblem decals.
- `rig_supplied.py`: skeleton, skinning, face controls, IK.
- `posing.py`: pose library.
- `actions.py`: action library.
- `export_chars.py`: delivery files.
- `verify_chars.py`: re-opens the files and tests the rigs.
- `scene_lesson.py`, `set_lesson.py`, `lesson_audio.py`: the test video.

## Skeleton (the same naming for both characters; `.L` and `.R` are the character's own left and right)

The bone hierarchy is:

```
Root
└─ Hips
   ├─ Spine ─ Chest ─ Neck ─ Head
   │                         ├─ Jaw
   │                         ├─ Eye.L/R ─ EyeLook.L/R
   │                         ├─ Brow.L/R
   │                         ├─ Cheek.L/R
   │                         └─ Face (control holder)
   │          Chest ─ Clavicle.L/R ─ Shoulder.L/R ─ Elbow.L/R ─ Wrist.L/R
   │                       └─ Index/Middle/Ring/Pinky/Thumb .01 → .02
   └─ Hip.L/R ─ Knee.L/R ─ Ankle.L/R ─ Toe.L/R
```

The control bones don't deform the mesh:

| Bone | What it does |
|---|---|
| `IK.Foot.L/R` | Foot IK targets (unparented). The leg follows; the ankle copies the control's rotation. |
| `Pole.Knee.L/R` | Knee direction (child of Root). |
| `IK.Hand.L/R` and `Pole.Elbow.L/R` | Arm IK. It is off by default (influence 0, the FK workflow): raise the "IK_Arm" constraint influence on `Elbow.L/R` to use it. |
| `Look.Target` | Eye aim. A Damped Track at influence 0.6 lets the eyes follow it. |
| `Face` | Holds the custom properties that drive the mouth. |

## Face and lip-sync controls

- **Mouth properties** on pose bone `Face`, from 0 to 1, with 1.4 allowed for exaggeration:
  - `mouth_open`, `mouth_wide`, `mouth_round`
  - `smile`, `frown`, `closed`

  Each property drives the matching shape key on `<Char>_MouthOpening` through a driver.
- **Jaw**: rotate `Jaw` about its X axis. In `posing.py` this is the `open` axis (degrees). It moves the lower mouth and chin beard.
- **Brows**: `Brow.L/R`. Move the location on Z to raise them; rotate to tilt (the `tilt` axis).
- **Cheeks**: `Cheek.L/R`. Move the location on Z to lift them for a smile.
- **Eyes**: `Look.Target` sets the gaze. For a blink, scale `Eye.L/R` on Z (1 = open, about 0.1 = closed).
- **Visemes** (`posing.VISEME`): REST, BMP, AEI, O, U, CDG, CH, TH, L, R. `lipsync.py` turns English speech into a per-frame viseme track:
  - It uses Kokoro TTS phonemes, timed against the audio loudness envelope.
  - `posing.viseme_pose()` turns that track into these controls, with ±2-frame coarticulation.

## Posing from Python

```python
import rigkit as K
from posing import *
p = over(rest_pose(), explain_open("L"), hand("L", "open"), EXPR["smile"])
K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, frame=1, loc=p["loc"])
K.set_face(arm, p["face"], frame=1)
```

Named axes, in degrees, are stored on the armature (`arm["axes"]`):

| Bones | Axes |
|---|---|
| Shoulder | `down`, `fwd`, `fwdx`/`swing` |
| Elbow | `bend`, `raise`, `twist` |
| Wrist | `twist`, `flex`, `side` |
| Fingers | `curl`, `spread` |
| Hips, Spine, Chest, Neck, Head, Root | `nod`, `turn`, `tilt` |
| Jaw | `open` |

Available presets:
- **Hand poses**: relaxed, open, point, fist, thumbs, grip, wave.
- **Expressions**: neutral, smile, happy, surprised, curious, thinking, serious, explaining, listening, concerned.

## Action library (in every .blend, FBX and GLB; 30 fps)

| Action | Content |
|---|---|
| `Idle` | 4-second breathing loop, with blinks, head drift and eye look |
| `Walk_Cycle` | In-place walk loop of 32 frames (2 steps): foot roll, pelvis bob and sway, arm swing, torso counter-rotation. In a shot, move `Root` and place `IK.Foot` (see `scene_lesson.Feet`) to plant the feet. |
| `Turn_Left_45` | Turn on the spot, with foot steps |
| `Explain` | Open-palm explaining gesture with beat motion |
| `Point` | Index-finger point with the head turning to follow |
| `Wave` | Raised-hand wave |
| `Thumbs_Up` | Thumbs-up gesture |
| `Nod_Yes` | Head nod |
| `Talk` | The character's test line, lip-synced |
| `Expressions` | One expression every 10 frames (the frame map is in the action's `poses` property) |
| `Visemes` | One mouth shape every 6 frames (the frame map is in the `visemes` property) |

## Technical corrections made to the supplied meshes (appearance kept)

1. **Orientation.** The supplied GLBs import lying on their backs: Z-up data was written into a Y-up file. They are rotated upright.
2. **Colour encoding.** The vertex colours are stored as sRGB but were being read as linear, which washed them out. They are converted so the olive suit and the blue coverall render as authored.
3. **Fingers.** The supplied fingers were short lumps fused to the palm, which can't bend. They were reshaped into two-segment fingers and thumbs, with the same material, colour, style and position, so the hands can point, grip, wave and make a fist.
4. **Trouser hems.** These were extended down to the shoe tops, closing the gap where the leg ended above the shoe.
5. **Bow tie.** It sat inside the beard, so it showed as red dots on the beard. It was moved down onto the shirt collar, as on the reference sheet. Its shape and colour are unchanged.
6. **Oman flag patch (engineer).** It sat inside the right upper sleeve, so it could not be seen. It was turned and seated on the outside of the upper arm, where the reference sheet shows it. Its shape and colours are unchanged.
7. **Ground contact.** The soles sat about 3 cm above the model origin, so the rig object is lowered to put the feet on the floor. This is an object offset only; no mesh was changed.
8. **Emblems.** The two simplified "PDO" placeholder badges (helmet front and chest) were replaced with decals.
   - The decals are cut pixel-for-pixel from the official logo file you supplied. They show the circular emblem only, without the wordmark.
   - The full logo, with its name, is kept for the film's outro only, under the earlier branding rule. Nothing in the logo was redrawn or recoloured.

## Known limitations

- **Construction.** The supplied models are built from separate primitive parts: the pack's README calls them blockout-grade.
  - The rig deforms them with blended joint weights: sleeves, legs and torso bend smoothly at the joints.
  - However, the parts are not one continuous sculpted skin, so extreme poses can show seams between parts.
- **Eyelids.** The models have no eyelids. Blinks are done by scaling the eyeball, and look natural at film distance.
- **Facial animation** uses a mouth shape-key set together with jaw, brow, cheek and eye bones. It is not a full facial muscle rig; there are no lip-corner bones and no tongue.
- **Sunglasses.** On the engineer, the dark lenses hide the eyes by design, so his expressions rely on the mouth, brows and head.
- **Drivers in exports.** Drivers (Face property → shape key) work in Blender only. The mouth animation in every action is baked on export:
  - the GLB has morph-target "weights" channels in all 11 animations;
  - the FBX re-imports with shape-key animation.

  For new animation in another engine, key the six shape keys (same names) directly.
- **Thumb range.** Each thumb has two segments and a limited range, so a thumbs-up reads weakly from most angles. The `Thumbs_Up` action exists, but it is the weakest hand pose.
- **Arm IK** is set up but off by default. The supplied animations use FK arms.
