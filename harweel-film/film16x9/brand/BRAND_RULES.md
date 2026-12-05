# PDO brand assets: rules and status

**Priority:** brand accuracy overrides every creative decision.

## Rules applied in this production

1. Only the official, supplied PDO artwork is used. It is never redrawn, re-modelled, AI-generated, or taken from the internet.
2. No change of any kind: shape, proportions, colours, lettering, spacing, symbol details or composition.
3. No distortion. The logo is never stretched, squashed, warped, bent, or seen in perspective on screen-space cards.
   - It is scaled only uniformly, and not beyond native resolution where that would visibly soften it.
4. **End card:**
   - The full logo is shown flat and front-on, centred, with generous clear space, on a clean background.
   - There are no effects on the logo itself: no glow, bevel, shadow, light sweep or colour grade.
   - The fade in and out uses opacity only.
5. **Vehicle and facility markings** appear only where an official reference shows them. Nothing unofficial is added.
6. **QC before any final render:** every frame region that contains the logo is compared with the master file.
   - Uniform-scale check.
   - Colour delta on the green and red fields.
   - Visual side-by-side.
   - The results are recorded in the production report.
7. If the correct file is not available, the logo is **not used** and the file is requested.

## Inspection of the files supplied so far (2026-12-05)

Background pixels were contrast-stretched ×8 to inspect them; the images are in `evidence/`.

| File (unmodified, SHA-256 in `SHA256SUMS.txt`) | Content | Finding | Usable on screen? |
|---|---|---|---|
| `PDO_Logo_Full_supplied_835x191.jpg` | Emblem + Arabic + "Petroleum Development Oman" | The background contains a **baked-in grey/white transparency checkerboard** (pixel values 237 / 254). It is a screenshot of a transparent image, not the original file. On an end card the checkerboard would be visible. | **No.** The artwork is correct, but the file is not clean. |
| `PDO_Lockup_ForOman_supplied_551x180.jpg` | **Co-branded lockup**: "لِعُمان FOR OMAN" mark + PDO logo | Not the standalone PDO logo; it also has a grey band in the lower background. | **No**, not as the PDO logo |
| `PDO_Emblem_supplied_324x240.jpg` | Emblem only | Faint screenshot artefacts (banding) in the near-white background, about 1–2 %. Low resolution. | Reference only |

Removing the checkerboard myself would mean re-processing the logo's edge pixels, which counts as modifying the artwork. **So no logo is placed in any shot until a clean official file is supplied.**

## Requested from PDO / the client

- **The official PDO logo master file:** SVG, EPS, AI or PDF vector, or a **PNG with real transparency** at least 1600 px wide.
  - Ideally both the full logo (emblem + Arabic + English) and the emblem alone.
- The **brand guidelines PDF**, covering clear-space rules, minimum size, approved backgrounds and approved colour values.
- **Vehicle livery references** (2024 Land Cruiser): photos or a livery drawing showing the door marking, the red roof and the roof number position.

## Where the PDO identity appears in the film

| Place | Asset | Status |
|---|---|---|
| Engineer coverall chest and helmet | emblem decal, made from the supplied emblem file during character production | colour measured within about 10–20 levels of the supplied art. **Will be re-made from the official vector and re-checked** when it arrives. |
| Final end card | full logo | **on hold**: needs the clean official file |
| Vehicle | door marking | **on hold**: needs livery references (the vehicle is not used until then) |
| Facility signage | none | not planned |
