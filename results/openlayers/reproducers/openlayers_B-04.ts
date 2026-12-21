#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as coordinate from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/coordinate.js";
import * as extent from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/extent.js";
import * as length from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/geom/flat/length.js";
import * as interior from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/geom/flat/interiorpoint.js";
import * as polyline from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/format/Polyline.js";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const x = norm(a, 9) - 4, y = norm(b, 9) - 4, c1 = [x, y];
      if (norm(d, 2) === 1)
        c1.push(norm(c, 9) - 4);
      const c2 = [x, y];
      if (norm(f, 2) === 1)
        c2.push(norm(e, 9) - 4);
      return ["ok", coordinate.equals(c1, c2) ? "true" : "false"];
    }
    if (op === 1) {
      const x = [-541, -540, -360, -181, -180, -179, -1, 0, 1, 179, 180, 181, 359, 360, 361, 540][norm(a, 16)], y = norm(b, 21) - 10, projection = { canWrapX: () => !0, getExtent: () => [-180, -90, 180, 90] }, out = coordinate.wrapX([x, y], projection);
      return ["ok", String(out[0]) + "," + String(out[1])];
    }
    if (op === 2) {
      if (norm(a, 7) === 0)
        return ["ok", String(length.linearRingLength([], 0, 0, 2))];
      const w = norm(b, 5) + 1, h = norm(c, 5) + 1, x = norm(d, 5) - 2, y = norm(e, 5) - 2, ring = [x, y, x + w, y, x + w, y + h, x, y + h, x, y];
      return ["ok", String(length.linearRingLength(ring, 0, ring.length, 2))];
    }
    if (op === 3) {
      const sx = norm(a, 11) - 5, sy = norm(b, 11) - 5, ex = norm(c, 11) - 5, ey = norm(d, 11) - 5, cx = norm(e, 7) - 3, cy = norm(f, 7) - 3, ext = [cx - 2, cy - 2, cx + 2, cy + 2];
      return ["ok", extent.intersectsSegment(ext, [sx, sy], [ex, ey]) ? "true" : "false"];
    }
    if (op === 4) {
      const dx = norm(a, 5) - 2, dy = norm(b, 5) - 2, flat = [dx, dy, dx + 10, dy, dx + 10, dy + 5, dx + 5, dy + 5, dx + 5, dy + 10, dx, dy + 10, dx, dy], centers = [dx + 5, dy + 5], res = interior.getInteriorPointOfArray(flat, 0, [flat.length], 2, centers, 0);
      return ["ok", Number.isFinite(res[0]) && Number.isFinite(res[1]) && Number.isFinite(res[2]) && res[2] >= 0 ? "good" : "bad:" + String(res[2])];
    }
    if (op === 5) {
      const unit = [1, 10, 100, 1000, 1e4][norm(a, 5)], x = (norm(b, 21) - 10) * unit + (norm(c, 7) - 3), y = (norm(d, 21) - 10) * unit + (norm(e, 7) - 3), enc = polyline.encodeFloats([x, y], 1e5), dec = polyline.decodeFloats(enc, 1e5);
      return ["ok", JSON.stringify(dec)];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [5,4,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "[-100003,-100003]"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
