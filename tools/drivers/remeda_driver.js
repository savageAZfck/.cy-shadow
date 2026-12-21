#!/usr/bin/env bun
// Arm B legacy driver for frozen remeda T0 public array utilities.
import * as R from "../../frozen/remeda/src/index.ts";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const len = norm(a, 6);
      const arr = [b, c, d, e, f].slice(0, len).map((x) => norm(x, 5));
      const res = R.chunk(arr, d);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 1) {
      const arr = [a, b, c, d].map((x) => norm(x, 4));
      const other = [e, f].map((x) => norm(x, 4));
      const res = R.difference(arr, other);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 2) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 4));
      const res = R.unique(arr);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 3) {
      const min = norm(b, 4);
      const max = min + norm(c, 4);
      const res = R.clamp(a, { min, max });
      return ["ok", String(res)];
    }
    if (op === 4) {
      const start = norm(a, 9) - 4;
      const end = norm(b, 9) - 4;
      const res = R.range(start, end);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 5) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 13) - 6);
      const res = R.sortBy(arr, (x) => x);
      return ["ok", JSON.stringify(res)];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37];

function generate(n, outPath) {
  let state = 0x12345678;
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
      const v = r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30;
      vals.push(v);
    }
    if (op === 0) {
      vals[0] = Math.floor(i / 6) % 6;
      vals[3] = (Math.floor(i / 36) % 7) - 2;
    } else if (op === 1) {
      vals[0] = i % 4;
      vals[1] = Math.floor(i / 4) % 4;
      vals[2] = Math.floor(i / 16) % 4;
      vals[3] = Math.floor(i / 64) % 4;
    } else if (op === 4) {
      vals[0] = Math.floor(i / 6) % 9 - 4;
      vals[1] = Math.floor(i / 54) % 9 - 4;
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
  0: "chunk size validation/partition mismatch",
  1: "difference preserves removed duplicates",
  2: "unique order/dedup mismatch",
  3: "clamp bounds mismatch",
  4: "range sequence mismatch",
  5: "sortBy ordering mismatch",
};
const INVARIANTS = {
  0: "chunk splits the array into consecutive groups of at most size elements and rejects size <= 0.",
  1: "difference returns the elements of the first array not present in the second, preserving order and duplicates of kept elements.",
  2: "unique keeps the first occurrence of each value in order.",
  3: "clamp returns the value bounded to [min, max].",
  4: "range(start, end) returns integers from start up to but not including end.",
  5: "sortBy sorts the array in ascending numeric order.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "remeda divergence",
    violated_invariant: INVARIANTS[op] || "Array utility result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as R from ${JSON.stringify(new URL("../../frozen/remeda/src/index.ts", import.meta.url).pathname)};
import fs from "node:fs";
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
