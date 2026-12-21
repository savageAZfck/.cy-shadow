#!/usr/bin/env bun
// Arm B legacy driver for frozen echarts T0 numeric/format utilities.
import * as ec from "/Users/adamclark/bad_apple/.cy-shadow/frozen/echarts/dist/echarts.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const d0 = norm(a, 9) - 4;
      const span = norm(b, 6) + 1;
      const d1 = d0 + span;
      const r0 = norm(c, 21) - 10;
      const k = norm(d, 7) - 3;
      const r1 = r0 + span * k;
      const val = d0 - 2 + norm(e, span + 5);
      const clamp = norm(f, 2) === 1;
      const res = ec.number.linearMap(val, [d0, d1], [r0, r1], clamp);
      const out = Math.abs(res) < 1e-9 ? 0 : res;
      return ["ok", String(out)];
    }
    if (op === 1) {
      const arr = [norm(a, 13) - 6, norm(b, 13) - 6, norm(c, 13) - 6, norm(d, 13) - 6, norm(e, 13) - 6];
      const sorted = ec.number.asc(arr);
      return ["ok", "S:" + sorted.join(",") + ":E"];
    }
    if (op === 2) {
      const CASES = [
        [1.005, 2],
        [2.675, 2],
        [1.25, 1],
        [2.5, 0],
        [1.234, 2],
        [0.615, 2],
        [10.075, 2],
        [0.125, 2],
        [1.235, 2],
        [1.015, 2],
      ];
      const cs = CASES[norm(a, 10)];
      return ["ok", String(ec.number.round(cs[0], cs[1]))];
    }
    if (op === 3) {
      const NUMS = [1234, 1234567, -1234567, 999, 1000, 1234567.89, -0.5, 0, 123456789012, 42];
      return ["ok", ec.format.addCommas(NUMS[norm(a, 10)])];
    }
    if (op === 4) {
      const STRS = ["foo-bar", "foo-bar-baz", "FOO-BAR", "hello-world-foo", "a-b", "my-var-name", "x", "", "foo-bar-baz-qux", "abc-def"];
      const up = norm(f, 2) === 1;
      return ["ok", ec.format.toCamelCase(STRS[norm(a, 10)], up)];
    }
    if (op === 5) {
      const PS = ["0.1", "0.01", "1.25", "10", "0.001", "3.4e-12", "1e-3", "0.0000001", "-0.25", "0", "abc", "1.2300"];
      return ["ok", String(ec.number.getPrecision(PS[norm(a, 12)]))];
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
      vals.push(r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30);
    }
    if (op === 0) {
      vals[0] = Math.floor(i / 6) % 9;
      vals[1] = Math.floor(i / 54) % 6;
      vals[4] = Math.floor(i / 324) % 11;
    }
    if (op === 2) vals[0] = Math.floor(i / 6) % 10;
    if (op === 3) vals[0] = Math.floor(i / 6) % 10;
    if (op === 4) {
      vals[0] = Math.floor(i / 6) % 10;
      vals[5] = Math.floor(i / 60) % 2;
    }
    if (op === 5) vals[0] = Math.floor(i / 6) % 12;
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
  0: "linearMap piecewise mapping mismatch",
  1: "asc numeric ordering mismatch",
  2: "round decimal precision mismatch",
  3: "addCommas thousands grouping mismatch",
  4: "toCamelCase normalization mismatch",
  5: "getPrecision decimal precision mismatch",
};
const INVARIANTS = {
  0: "linearMap maps val linearly from domain to range and clamps to range endpoints only when clamp is true.",
  1: "asc sorts an array of numbers in ascending order in place and returns it.",
  2: "round(x, precision) must round a decimal value to the nearest value at the requested precision.",
  3: "addCommas must insert a comma every three integer digits of decimal numeric values.",
  4: "toCamelCase must convert dash-separated lowercase identifiers to camelCase and optionally uppercase the first character.",
  5: "getPrecision returns the number of decimal digits needed to represent a numeric value.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "echarts divergence",
    violated_invariant: INVARIANTS[op] || "ECharts utility result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as ec from "/Users/adamclark/bad_apple/.cy-shadow/frozen/echarts/dist/echarts.js";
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
