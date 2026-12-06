# The Distance (final): what was tested and what was verified

**Files:** `The_Distance_F-35.pptx` (32 slides, 7.96 MB, fully editable) and `The_Distance_Presenter_Script.docx`.

**Testing limits.**
- **Verified** means checked here: OpenXML schema validation, a scripted inspection of the slide XML, a LibreOffice PDF export of every slide, and a visual review of each slide.
- **Not tested:** this environment has no Microsoft PowerPoint. I could not run Slide Show mode. Zoom and Morph motion and sound have **not** been watched in PowerPoint (see section 5).

## 1. Changes in this pass

| # | Request | What was done | Status |
|---|---|---|---|
| 1 | Circle over the slide 1 title | It was a slide object: a translucent "Flash" oval used for a zoom-burst effect, visible in Normal view. It and its two animation steps are deleted. The impact sound now plays with the subtitle | **Verified**: the scripted check finds no "Flash" object on any slide |
| 2 | Logos | Slide 1: official white logo, 5.2 in, centred above the title. Slides 2–31: official full-colour logo, 4.4 in, same position on all 30. Slide 32: unchanged (6.6 in). All byte-identical to the template files, native proportions | **Verified** (file hash, size, aspect ratio 1.000) |
| 3 | Slide 31 finale | The slide builds in three clicks. The evidence is grouped higher. Then a short green rule appears, and after a 0.9 s pause the question zooms in on its own at 42 pt with a soft green glow, with clear space above it. The script pauses before the line | **Verified** in the PDF. Animation timing not watched in PowerPoint |
| 4 | Dense slides | Minimum text size raised to 10 pt for content (9 pt navigation, 7 pt photo credits). The RCS labels have dark backing plates. The paradox, B-29, carousel and smile slides were re-laid out to fit. The footer labels moved below the progress-bar jet, which overlapped them. Nothing essential removed | **Verified**: no text overlaps in the PDF of all 32 slides |
| 7 | Facts and attributions | Five corrections: the Renbarger quote attribution, the B-29 span (43 m), the Silverplate wording, Mach figures in place of "1.5×", and the "preliminary Pentagon estimate" wording. The Gaza "no air defence" line is attributed to the documentary, and "18 days" is dropped. Full table and sources in `Source_and_Accuracy_Report.md` (last section) | **Verified** against outside sources |
| 8 | No unnecessary redesign | Layout, palette, chapters and techniques kept as in v5 | — |

## 2. Scripted checks on the final file

| Check | Result |
|---|---|
| Schema validation | Passed |
| Hyperlinks (map panels, menu, carousel, ◂ MISSION MAP) | 0 broken |
| Colours outside the PDO template palette (plus neutral greys) | None |
| Zoom objects (`!!z_`): exactly one per chapter opener, none animated | Passed: slides 3, 5, 13, 16, 19, 26, 31 |
| Leftover snapshot images or fade-outs (the cause of the old flash) | None |
| Click cues: deck vs. script, slide by slide | 37 = 37, matching |

## 3. Timing (estimate, not a timed run-through)

The script has 1,643 spoken words plus about 22 s of marked pauses.

| Speaking pace | Duration |
|---|---|
| 120 words/min (slow) | 14:04 |
| 130 words/min (typical) | **13:00** |
| 140 words/min (brisk) | 12:06 |

This is within the 15-minute maximum at any of these paces. To reach this, I tightened the radar, ghost, helmet and paradox narration; no content points were dropped. A real rehearsal with a stopwatch is still the only true test.

## 4. Zoom paths: how the flash is prevented

The flash came from a full-screen snapshot that faded out under each chapter opener. That mechanism is gone. A map panel and its chapter opener now share **one picture** with the same Morph name, so PowerPoint zooms the same image both ways and has no second image to swap in.

Paths and expected behaviour:
- **Map → each of the 7 chapters:** the panel grows into the background.
- **Opener → ◂ MISSION MAP:** the background shrinks back into its panel.
- **Map → map:** the panels slide.
- **Other chapter slides → map:** the map fades in.

I verified this structurally on every path. I have **not** watched it in Slide Show.

## 5. Please run before presenting (about 5 minutes in PowerPoint)

1. Use PowerPoint 2019 or Microsoft 365 (Morph is needed). Start the Slide Show from slide 1. Confirm that no circle appears and that the title is clean.
2. On the map, click each of the 7 panels in turn, then ◂ MISSION MAP. In both directions, watch for any frame where the full chapter slide appears and then disappears.
3. Go to slide 31 and click three times. The question should arrive last, alone, after the pause.
4. If anything flickers, note the slide number and the click, and I will fix it.
