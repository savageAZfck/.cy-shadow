#!/usr/bin/env bun
// Arm B legacy driver for frozen liquidjs T0 filters and coercions.
import { Liquid } from "/tmp/cy_shadow_runtime/liquidjs_dist/liquid.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;
const engine = new Liquid();

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const S = ["3", "-2", "abc", "", "10", "0"];
      const s = S[norm(a, 6)];
      const bv = norm(b, 11) - 5;
      const out = engine.parseAndRenderSync("{{ s | plus: b }}", { s, b: bv });
      return ["ok", out];
    }
    if (op === 1) {
      const av = norm(a, 11) - 5;
      const bv = norm(b, 5) + 1;
      const out = engine.parseAndRenderSync("{{ a | modulo: b }}", { a: av, b: bv });
      return ["ok", out];
    }
    if (op === 2) {
      const S = ["", "a", "aaa", "aaaaa", "aaaaaaa"];
      const s = S[norm(a, 5)];
      const off = norm(c, 15) - 7;
      const len = norm(b, 5);
      const out = engine.parseAndRenderSync("{{ s | slice: o, l }}", { s, o: off, l: len });
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 3) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 13) - 6);
      const out = engine.parseAndRenderSync('{{ arr | sort | join: "," }}', { arr });
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 4) {
      const av = norm(a, 401) - 200;
      const p = -(norm(b, 2) + 1);
      const out = engine.parseAndRenderSync("{{ a | round: p }}", { a: av, p });
      return ["ok", out];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37];

function generate(n, outPath) {
  let state = 0x5A17C0DE;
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
      const v = r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30;
      vals.push(v);
    }
    if (op === 0) vals[0] = Math.floor(i / 5) % 6;
    else if (op === 1) vals[0] = Math.floor(i / 5) % 11 - 5;
    else if (op === 2) {
      vals[0] = Math.floor(i / 5) % 5;
      vals[2] = Math.floor(i / 25) % 15 - 7;
    } else if (op === 4) {
      vals[0] = Math.floor(i / 5) % 401 - 200;
      vals[1] = Math.floor(i / (5 * 401)) % 2;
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
  0: "plus coercion of non-numeric strings yields NaN",
  1: "modulo returns negative remainder for negative input",
  2: "slice clamps out-of-range negative offset instead of empty",
  3: "sort ordering mismatch",
  4: "round negative ties away from zero mismatch",
};
const INVARIANTS = {
  0: "Liquid plus coerces non-numeric strings to 0 before adding.",
  1: "Liquid modulo uses mathematical modulo with sign of divisor (Ruby semantics).",
  2: "Liquid slice returns empty for offsets before the start, negative lengths, or offsets past the end.",
  3: "Liquid sort orders numeric elements ascending.",
  4: "Liquid round rounds half away from zero at the requested negative precision.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "liquidjs divergence",
    violated_invariant: INVARIANTS[op] || "Filter result must match Liquid semantics.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import { Liquid } from "/tmp/cy_shadow_runtime/liquidjs_dist/liquid.js";
const norm = (x, m) => Math.abs(x) % m;
const engine = new Liquid();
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
