#!/usr/bin/env bun
// Arm B legacy driver for frozen openlayers T0 coordinate/extent/flat-geometry/polyline semantics.
import * as coordinate from "../../frozen/openlayers/src/ol/coordinate.js";
import * as extent from "../../frozen/openlayers/src/ol/extent.js";
import * as length from "../../frozen/openlayers/src/ol/geom/flat/length.js";
import * as interior from "../../frozen/openlayers/src/ol/geom/flat/interiorpoint.js";
import * as polyline from "../../frozen/openlayers/src/ol/format/Polyline.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const x = norm(a, 9) - 4;
      const y = norm(b, 9) - 4;
      const c1 = [x, y];
      if (norm(d, 2) === 1) c1.push(norm(c, 9) - 4);
      const c2 = [x, y];
      if (norm(f, 2) === 1) c2.push(norm(e, 9) - 4);
      return ["ok", coordinate.equals(c1, c2) ? "true" : "false"];
    }
    if (op === 1) {
      const XS = [-541, -540, -360, -181, -180, -179, -1, 0, 1, 179, 180, 181, 359, 360, 361, 540];
      const x = XS[norm(a, 16)];
      const y = norm(b, 21) - 10;
      const projection = { canWrapX: () => true, getExtent: () => [-180, -90, 180, 90] };
      const out = coordinate.wrapX([x, y], projection);
      return ["ok", String(out[0]) + "," + String(out[1])];
    }
    if (op === 2) {
      if (norm(a, 7) === 0) {
        return ["ok", String(length.linearRingLength([], 0, 0, 2))];
      }
      const w = norm(b, 5) + 1;
      const h = norm(c, 5) + 1;
      const x = norm(d, 5) - 2;
      const y = norm(e, 5) - 2;
      const ring = [x, y, x + w, y, x + w, y + h, x, y + h, x, y];
      return ["ok", String(length.linearRingLength(ring, 0, ring.length, 2))];
    }
    if (op === 3) {
      const sx = norm(a, 11) - 5;
      const sy = norm(b, 11) - 5;
      const ex = norm(c, 11) - 5;
      const ey = norm(d, 11) - 5;
      const cx = norm(e, 7) - 3;
      const cy = norm(f, 7) - 3;
      const ext = [cx - 2, cy - 2, cx + 2, cy + 2];
      const hit = extent.intersectsSegment(ext, [sx, sy], [ex, ey]);
      return ["ok", hit ? "true" : "false"];
    }
    if (op === 4) {
      const dx = norm(a, 5) - 2;
      const dy = norm(b, 5) - 2;
      const flat = [dx, dy, dx + 10, dy, dx + 10, dy + 5, dx + 5, dy + 5, dx + 5, dy + 10, dx, dy + 10, dx, dy];
      const centers = [dx + 5, dy + 5];
      const res = interior.getInteriorPointOfArray(flat, 0, [flat.length], 2, centers, 0);
      const ok = Number.isFinite(res[0]) && Number.isFinite(res[1]) && Number.isFinite(res[2]) && res[2] >= 0;
      return ["ok", ok ? "good" : "bad:" + String(res[2])];
    }
    if (op === 5) {
      const units = [1, 10, 100, 1000, 10000];
      const unit = units[norm(a, 5)];
      const x = (norm(b, 21) - 10) * unit + (norm(c, 7) - 3);
      const y = (norm(d, 21) - 10) * unit + (norm(e, 7) - 3);
      const enc = polyline.encodeFloats([x, y], 1e5);
      const dec = polyline.decodeFloats(enc, 1e5);
      return ["ok", JSON.stringify(dec)];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 9, -9, 10, -10, 11, -11, 13, -13, 15, -15, 20, -20, 37, -37, 100, -100, 180, -180, 360, -360, 540, -540];

function generate(n, outPath) {
  let state = 0x0A11CE55;
  const nxt = () => {
    let x = state >>> 0;
    x ^= (x << 13) >>> 0;
    x ^= x >>> 17;
    x ^= (x << 5) >>> 0;
    state = x >>> 0;
    return state;
  };
  const lines = [];
  for (let i = 0; i < n; i++) {
    const op = i % 6;
    const vals = [];
    for (let j = 0; j < 6; j++) {
      const r = nxt();
      vals.push(r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30);
    }
    if (op === 0) {
      vals[2] = (Math.floor(i / 6) % 9) - 4;
      vals[3] = Math.floor(i / 6) % 2;
      vals[4] = (Math.floor(i / 12) % 9) - 4;
      vals[5] = Math.floor(i / 12) % 2;
    } else if (op === 1) {
      vals[0] = Math.floor(i / 6) % 16;
    } else if (op === 2) {
      vals[0] = Math.floor(i / 6) % 7;
    } else if (op === 5) {
      vals[0] = Math.floor(i / 6) % 5;
    }
    lines.push([op, ...vals].join(","));
  }
  fs.writeFileSync(outPath, lines.join("\n") + "\n");
}

function run(manifestPath, inputsPath, outputsPath) {
  const lines = fs.readFileSync(inputsPath, "utf8").split("\n").filter((l) => l.trim().length > 0);
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    const f = lines[i].split(",").map(Number);
    const [status, payload] = logic(f[0], f[1], f[2], f[3], f[4], f[5], f[6]);
    out.push(`L ${i} ${status} ${payload}`);
  }
  fs.writeFileSync(outputsPath, out.join("\n") + (out.length ? "\n" : ""));
}

const TITLES = {
  0: "coordinate.equals ignores length differences and is asymmetric",
  1: "coordinate.wrapX leaves upper world boundary unwrapped",
  2: "linearRingLength returns NaN for empty linear ring",
  3: "extent.intersectsSegment mismatch for axis-aligned/boundary segments",
  4: "polygon interior point has non-finite horizontal intersection length",
  5: "Polyline encode/decode round-trip corrupts large magnitudes",
};
const INVARIANTS = {
  0: "coordinate.equals(c1, c2) is true only when both coordinates have the same length and identical components.",
  1: "coordinate.wrapX wraps x into the projection extent [minX, maxX), lower inclusive and upper exclusive.",
  2: "linearRingLength is zero for an empty linear ring and equals the exact closed perimeter for an axis-aligned rectangle.",
  3: "extent.intersectsSegment reports whether the closed segment between start and end touches the closed axis-aligned extent.",
  4: "getInteriorPointOfArray returns finite X, Y and a non-negative horizontal intersection length for a valid L-shaped polygon.",
  5: "Polyline encodeFloats followed by decodeFloats round-trips integer coordinates exactly at the default 1e5 factor.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "openlayers divergence",
    violated_invariant: INVARIANTS[op] || "OpenLayers utility result must match its documented contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as coordinate from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/coordinate.js";
import * as extent from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/extent.js";
import * as length from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/geom/flat/length.js";
import * as interior from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/geom/flat/interiorpoint.js";
import * as polyline from "/Users/adamclark/bad_apple/.cy-shadow/frozen/openlayers/src/ol/format/Polyline.js";
const norm = (x, m) => Math.abs(x) % m;
const logic = ${logic.toString()};
const fields = ${JSON.stringify(fields)};
const r = logic(...fields);
const expected = [${JSON.stringify(oracleStatus)}, ${JSON.stringify(oraclePayload)}];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
`;
  fs.writeFileSync(outPath, code);
  fs.chmodSync(outPath, 0o755);
}

const cmd = process.argv[2];
if (cmd === "generate") generate(Number(process.argv[3]), process.argv[4]);
else if (cmd === "run") run(process.argv[3], process.argv[4], process.argv[5]);
else if (cmd === "describe") describe(process.argv[3], process.argv[4], process.argv[5]);
else if (cmd === "repro") repro(process.argv[3], process.argv[4], process.argv[5], process.argv[6] || "", process.argv[7] || "");
else { console.error("unknown command " + cmd); process.exit(2); }
