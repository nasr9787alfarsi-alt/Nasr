// F-35 planform geometry (metres). x lateral (right half), y from nose (0) to tail (15.7)
const half = [
  [0, 0], [0.28, 0.9], [0.62, 2.1], [0.92, 3.3], [1.12, 4.4], [1.38, 5.3], [1.62, 6.1], [1.70, 6.7],
  [5.35, 9.2], [5.35, 10.35], [2.05, 11.45], [1.95, 12.0],
  [3.35, 14.05], [3.35, 14.85], [1.55, 15.25], [0.62, 15.45], [0.5, 15.75], [0, 15.75],
];
// F-35C: bigger wing (span 13.1 m), same fuselage
const halfC = [
  [0, 0], [0.28, 0.9], [0.62, 2.1], [0.92, 3.3], [1.12, 4.4], [1.38, 5.3], [1.62, 6.1], [1.70, 6.5],
  [6.55, 9.6], [6.55, 10.75], [2.05, 11.75], [1.95, 12.1],
  [3.55, 14.05], [3.55, 14.9], [1.55, 15.3], [0.62, 15.5], [0.5, 15.75], [0, 15.75],
];
function mirror(pts) {
  const r = pts.slice();
  const l = pts.slice().reverse().filter(p => p[0] !== 0).map(p => [-p[0], p[1]]);
  return r.concat(l);
}
const outline = mirror(half);
const outlineC = mirror(halfC);
const canopy = [[0, 2.35], [0.42, 3.0], [0.52, 4.1], [0.38, 5.0], [0, 5.4], [-0.38, 5.0], [-0.52, 4.1], [-0.42, 3.0]];
const vtail = s => [[s * 1.05, 11.1], [s * 1.45, 11.0], [s * 2.05, 14.2], [s * 2.05, 14.95], [s * 1.55, 14.95]];
const bay = s => [[s * 0.25, 7.2], [s * 1.0, 7.2], [s * 1.0, 10.8], [s * 0.25, 10.8]];
const liftfan = [[-0.55, 5.6], [0.55, 5.6], [0.55, 6.9], [-0.55, 6.9]];

/**
 * Map a polygon (metres) to a pptxgenjs custGeom spec.
 * orient: 'left' (nose points left), 'up' (nose up), 'right'
 * (ox, oy) = slide position (inches) of the aircraft's nose-tip reference frame origin:
 *  - for 'left': origin is nose tip, aircraft extends to +x; lateral axis is y (centre line at oy)
 *  - for 'up': origin is nose tip, aircraft extends to +y; centre line at ox
 */
function toShape(poly, ox, oy, k, orient) {
  const P = poly.map(([x, y]) => {
    if (orient === 'left') return [ox + y * k, oy + x * k];
    if (orient === 'right') return [ox - y * k, oy + x * k];
    return [ox + x * k, oy + y * k]; // up
  });
  const xs = P.map(p => p[0]), ys = P.map(p => p[1]);
  const minx = Math.min(...xs), miny = Math.min(...ys);
  const w = Math.max(...xs) - minx, h = Math.max(...ys) - miny;
  const points = P.map((p, i) => ({ x: p[0] - minx, y: p[1] - miny, ...(i === 0 ? { moveTo: true } : {}) }));
  points.push({ close: true });
  return { x: minx, y: miny, w: Math.max(w, 0.01), h: Math.max(h, 0.01), points };
}
// map a single point
function pt([x, y], ox, oy, k, orient) {
  if (orient === 'left') return [ox + y * k, oy + x * k];
  if (orient === 'right') return [ox - y * k, oy + x * k];
  return [ox + x * k, oy + y * k];
}
module.exports = { half, outline, outlineC, canopy, vtail, bay, liftfan, toShape, pt };
