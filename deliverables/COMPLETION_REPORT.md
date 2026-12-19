# Completion Report — revision 3 (art-direction corrections)

## Files
| File | Size |
|---|---|
| `Smart_Solar_EV_Final_Review_Premium.pptx` (editable, 16:9, 31 slides) | 6.6 MB |
| `Smart_Solar_EV_Final_Review_Premium_preview.pdf` (31 pages) | 5.6 MB |
| `CREATIVE_PLAN.md` (colour system, line language, slide-by-slide narrative map) | — |

## What changed in this revision
- **Colour system rebuilt:**
  - Midnight navy background, with muted teal as the single primary accent.
  - Muted amber only for electrical power and energy.
  - Muted terracotta only for limitations.
  - Pink, saturated green and bright gold removed from every slide and all 3D renders.
  - The Slow, Medium and Fast branches use one amber family at three intensities.
  - The background glows are now blue-grey only.
- **Logo:** your supplied file is used on slides 1 and 31, with no redrawing, recolouring or effects. The old logo is no longer used. The file arrived with a solid black background, not a transparent one, so I made only those black background pixels transparent again. The logo artwork itself is unchanged.
- **Story:**
  - Ten chapters, following the concept "From sunlight to smarter mobility".
  - Every slide's kicker shows its chapter number.
  - The contents slide is now a chapter roadmap.
  - Three moves, all explained in CREATIVE_PLAN.md:
    - Introduction now comes before the Abstract.
    - The programmed-behaviour slides now come before the charging-modes and evidence slides.
    - Charging modes now lead into the measured evidence.
  - All 31 original slides are kept.
- **Energy pathway:** an amber line across the bottom of every slide fills chapter by chapter, and Morph animates its growth. It is empty on slide 1 and complete on slide 31.
- **Line language, the same in the 2D diagrams and the 3D model:**
  - amber solid = battery or solar power;
  - amber dashed = grid-fed supply;
  - teal solid = monitoring (INA219 → Arduino);
  - teal dashed = control and communication.
- **Bookend:** slide 31 repeats slide 1's 3D framing and logo, and adds the team names, IDs and supervisor.

## Content preservation
- **Speaker notes:** each slide's notes give its chapter, its original slide number and the full, unedited original text.
- **Facts checked automatically in the final file; all present:**
  - INA219 test: 12.488 V, 0.4000 mV, 3.800 mA, ≈0.047 W (47 mW)
  - I2C addresses 0x40/0x41/0x44; SDA 20, SCL 21
  - Pins: IR 7/9/11, LEDs 8/10/12, buttons 2/3/4, servo pin 6
  - LCD: 16 × 4
  - Branch currents: 3/13/30 mA (preliminary)
  - References [9]–[18]
  - All five names and IDs exactly as in the original, plus the supervisor's name
  - The original wording of the slide 30 captions
- **No overclaims:** the 12V demonstrator scope, the lab-scale labels, readings that were not measured at the same time, and functions not yet implemented are all stated.

## Checks actually performed
- **Package check:** the OOXML validator reports "All validations PASSED".
- **Opened programmatically (python-pptx):** 31 slides at 16:9; the original-slide order in the notes was verified.
- **Exported to PDF with LibreOffice:** 31 pages. Every page was inspected visually. Issues found and fixed: the footer wrapping, the logo spacing, the slide 31 line wrap and the pink model-cell wraps.
- **Links:** no external links. All 54 media files are embedded and duplicates removed.
- **Fonts:** only Calibri and Courier New are used on the slides.

## Limitations
- **Not tested in Microsoft PowerPoint.** All visual checks were done with LibreOffice.
- **Morph and animations not previewed.** LibreOffice cannot play them. PowerPoint 2019, 2021 or 365 should play them; older versions fall back to a fade.
- **Logo resolution:** the supplied logo is 412 × 137 px once trimmed. It is sharp enough on screen at the size used, but a higher-resolution original would be crisper on a projector.
- **3D visuals are images.** They are pre-rendered and cannot be rotated in PowerPoint; all text, shapes and tables are editable.
