# V3 Character Rig Guide (Teacher and Engineer)

Both characters share the same 71-bone skeleton and the same control names, so poses, gestures and lip-sync data work on either.

## Opening the files
- `Teacher_Final.blend` and `Engineer_Final.blend` are self-contained: all images are packed and there are no linked libraries.
- The character sits in a collection named after it (`Teacher` / `Engineer`). The armature object is `<Kind>_Rig`.
- `Combined/Both_Characters.blend` LINKS the two character files (relative paths) with editable library overrides. Keep the folder structure when copying.

## Body controls
| Area | Bones | Notes |
|---|---|---|
| Root / torso | `Root`, `Hips`, `Spine`, `Chest`, `Neck`, `Head` | FK. Move `Hips` to raise or lower the body; the IK feet stay planted. |
| Arms | `Clavicle.L/R`, `Shoulder.L/R`, `Elbow.L/R`, `Wrist.L/R` | FK by default. |
| Arm IK | `IK.Hand.L/R`, `Pole.Elbow.L/R` | Constraint `IK_Arm` on `Elbow.*`, influence 0 = FK, 1 = IK. Animate the influence to switch. |
| Legs | `Hip.L/R`, `Knee.L/R`, `Ankle.L/R`, `Toe.L/R` | IK by default (constraint `IK` on `Knee.*`). Set its influence to 0 for FK. |
| Leg IK | `IK.Foot.L/R`, `Pole.Knee.L/R` | Ankle copies the IK foot's rotation. |
| Fingers | `Index/Middle/Ring/Pinky/Thumb.01-.03.L/R` | Three joints per finger and thumb. |

## Face controls
| Control | How |
|---|---|
| Jaw | `Jaw` bone rotation (open, side). Head, beard and mouth interior follow. |
| Eyes | `Look.Target` (the eyes aim at it with Damped Track). |
| Blink / lids | `Lid_up.L/R`, `Lid_low.L/R` rotation. Full blink: upper about 36 deg (Teacher) / 34 deg (Engineer), lower 13 deg. |
| Brows | `Brow.L/R`: move up/down; tilt by rotation. |
| Shape keys | Custom properties on the `Face` bone, 0 to 1.5: `smile`, `frown`, `wide`, `round`, `press`, `fv`, `upper_up`, `brow_inner_up`, `brow_down`, `sneer`. Drivers apply them to the head, beard, moustache and brows together. |

## Expressions and visemes (as tested; values in `posing_v3.py`)
- **Expressions:** neutral, smile, wide smile, surprise, confusion, concern, thinking, talking, blink, eye direction.
- **English visemes (12):** REST, AA, EH, EE, OH, OO, MBP, FV, TH, L, CH, R. Each is a combination of Face properties plus a jaw angle (`posing_v3.VISEME`).

## Exported files (.glb / .fbx)
- Mesh, skeleton, skin weights and the facial shape keys (as morph targets / blend shapes) are exported.
- Not exported, because neither format can carry them:
  - Blender drivers. In other applications, set the morph targets directly; the morph names match the Face property names.
  - IK constraints and the Damped Track eye aim. Rebuild these in the target application, or bake the animation in Blender before exporting.
- Materials are Blender procedural shaders. glTF and FBX carry only their base colours and roughness, so other applications will show simplified materials.
