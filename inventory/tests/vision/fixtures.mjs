// Synthetic test "parts" (clearly artificial; used for deterministic pipeline
// and browser tests – NOT for accuracy figures, see tests/vision/eval.mjs).
import sharp from "sharp";

export async function part({ w = 900, h = 700, body = "#e6e6e6", accent = "#1f6feb", label = "C16", shape = "rect", bg = "#7a7a7a" } = {}) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">
    <rect width="100%" height="100%" fill="${bg}"/>
    ${shape === "rect" ? `<rect x="${w * 0.3}" y="${h * 0.1}" width="${w * 0.4}" height="${h * 0.8}" rx="18" fill="${body}" stroke="#333" stroke-width="6"/>
      <rect x="${w * 0.42}" y="${h * 0.42}" width="${w * 0.16}" height="${h * 0.16}" fill="${accent}"/>`
    : `<circle cx="${w / 2}" cy="${h / 2}" r="${h * 0.38}" fill="${body}" stroke="#222" stroke-width="8"/><circle cx="${w / 2}" cy="${h / 2}" r="${h * 0.14}" fill="${accent}"/>`}
    <text x="${w / 2}" y="${h * 0.3}" font-size="${h * 0.08}" text-anchor="middle" font-family="sans-serif" fill="#111">${label}</text></svg>`;
  return sharp(Buffer.from(svg)).jpeg({ quality: 90 }).toBuffer();
}

/** Same part photographed differently: rotated, brighter, cropped. */
export async function variant(buf, { angle = 8, brightness = 1.15, crop = 0.9 } = {}) {
  const m = await sharp(buf).metadata();
  const cw = Math.round(m.width * crop), ch = Math.round(m.height * crop);
  const cropped = await sharp(buf).extract({ left: Math.round((m.width - cw) / 2), top: Math.round((m.height - ch) / 2), width: cw, height: ch }).toBuffer();
  return sharp(cropped).rotate(angle, { background: "#7a7a7a" }).modulate({ brightness }).jpeg().toBuffer();
}
