// Similarity -> label. The thresholds are calibrated on the measured test set
// (tests/vision/eval.mjs; README §18.6) and can be tuned per site with
// VISION_STRONG / VISION_POSSIBLE once real photos of your own stock exist.
//
// The label describes how much the PHOTOS look alike. It is never an
// identification: the technician must check the part number on the label.
export const BANDS = {
  strong: Number(process.env.VISION_STRONG) || 0.8,
  possible: Number(process.env.VISION_POSSIBLE) || 0.6,
};
// Two different products closer than this are flagged as look-alikes.
export const LOOKALIKE_GAP = 0.04;

/** @returns {"strong"|"possible"|"weak"} */
export function bandOf(similarity) {
  if (similarity >= BANDS.strong) return "strong";
  if (similarity >= BANDS.possible) return "possible";
  return "weak";
}
