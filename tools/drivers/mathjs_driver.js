#!/usr/bin/env bun
// Arm B legacy driver for frozen mathjs T0 arithmetic and function semantics.
import * as math from "/tmp/cy_shadow_runtime/mathjs/src/index.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const eidx = norm(c, 6);
      let expr;
      if (eidx === 0) expr = `${a} + ${b} * ${b}`;
      else if (eidx === 1) expr = `(${a} + ${b}) * ${b}`;
      else if (eidx === 2) expr = `-${norm(a, 9)} ^ 2`;
      else if (eidx === 3) expr = `2 ^ 3 ^ ${norm(a, 3)}`;
      else if (eidx === 4) expr = `mod(${norm(a, 11) - 5}, ${norm(b, 5) + 1})`;
      else expr = `${norm(a, 8)}!`;
      return ["ok", String(math.evaluate(expr))];
    }
    if (op === 1) {
      const av = norm(a, 401) - 200;
      return ["ok", String(math.round(av / 10))];
    }
    if (op === 2) {
      const av = norm(a, 41) - 20;
      const bv = norm(b, 41) - 20;
      return ["ok", String(math.gcd(av, bv))];
    }
    if (op === 3) {
      const n = norm(a, 13);
      const k = norm(b, n + 1);
      return ["ok", String(math.combinations(n, k))];
    }
    if (op === 4) {
      const av = norm(a, 11) - 5;
      const bv = norm(b, 11) - 5;
      const cv = norm(c, 11) - 5;
      const dv = norm(d, 11) - 5;
      return ["ok", String(math.det([[av, bv], [cv, dv]]))];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

function generate(n, outPath) {
  let state = 0x31415926;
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
    const op = i % 5;
    const vals = [];
    for (let j = 0; j < 6; j++) {
      const r = nxt();
      vals.push((r >>> 10) % 25 - 12);
    }
    if (op === 0) {
      vals[0] = Math.floor(i / 5) % 25 - 12;
      vals[1] = Math.floor(i / 125) % 25 - 12;
      vals[2] = Math.floor(i / 3125) % 6;
    } else if (op === 1) {
      vals[0] = Math.floor(i / 5) % 401 - 200;
    } else if (op === 2) {
      vals[0] = Math.floor(i / 5) % 41 - 20;
      vals[1] = Math.floor(i / 205) % 41 - 20;
    } else if (op === 3) {
      vals[0] = Math.floor(i / 5) % 13;
      vals[1] = Math.floor(i / 65) % 13;
    } else {
      vals[0] = Math.floor(i / 5) % 11 - 5;
      vals[1] = Math.floor(i / 55) % 11 - 5;
      vals[2] = Math.floor(i / 605) % 11 - 5;
      vals[3] = Math.floor(i / 6655) % 11 - 5;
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
  0: "expression evaluation mismatch",
  1: "rounding mismatch",
  2: "gcd mismatch",
  3: "combinations mismatch",
  4: "determinant mismatch",
};
const INVARIANTS = {
  0: "mathjs expression evaluation follows operator precedence, associativity, mod sign and factorial definitions.",
  1: "math.round rounds half away from zero.",
  2: "math.gcd returns the non-negative greatest common divisor.",
  3: "math.combinations(n, k) returns the binomial coefficient for 0 <= k <= n.",
  4: "2x2 determinant equals ad - bc.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "mathjs divergence",
    violated_invariant: INVARIANTS[op] || "mathjs result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as math from "/tmp/cy_shadow_runtime/mathjs/src/index.js";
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
