#!/usr/bin/env bun
// Arm B legacy driver for frozen msgpack-javascript T0 encode/decode.
import * as M from "../../frozen/msgpack-javascript/src/index.ts";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;
const hex = (v) => Buffer.from(M.encode(v)).toString("hex");

function fmt(v) {
  if (v === null) return "null";
  if (Array.isArray(v)) return v.map(fmt).join(",");
  if (typeof v === "object") return Object.keys(v).sort().map((k) => k + "=" + fmt(v[k])).join(",");
  return String(v);
}

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) return ["ok", hex(a)];
    if (op === 1) {
      const len = norm(a, 40);
      const s = "a".repeat(len);
      return ["ok", hex(s)];
    }
    if (op === 2) {
      const count = norm(a, 6);
      const arr = [b, c, d, e, f].slice(0, count);
      return ["ok", hex(arr)];
    }
    if (op === 3) return ["ok", hex({ a: a, b: b })];
    if (op === 4) {
      const V = ["cc80", "ff", "d0df", "920102", "81a16101", "d903616263", "c1", "cc8001", "c0", "cb3ff8000000000000"];
      const v = M.decode(Buffer.from(V[norm(a, 10)], "hex"));
      return ["ok", "S:" + fmt(v) + ":E"];
    }
    if (op === 5) {
      const F = [0.5, 1.5, 2.5, -1.5];
      return ["ok", hex(F[norm(a, 4)])];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 7, 8, 31, 32, 63, 64, 127, 128, 255, 256, 511, 512, 32767, 32768, 65535, 65536,
  2147483647, 2147483648, 4294967295, 4294967296, -32, -33, -127, -128, -129, -32768, -32769, -2147483648, -2147483649];

function generate(n, outPath) {
  let state = 0x7E57C0DE;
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
      vals.push(r % 100 < 80 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 601) - 300);
    }
    if (op === 0) vals[0] = BOUNDARY[(Math.floor(i / 6) + (i % 3)) % BOUNDARY.length];
    else if (op === 1) vals[0] = Math.floor(i / 6) % 40;
    else if (op === 2) vals[0] = Math.floor(i / 6) % 6;
    else if (op === 4) vals[0] = Math.floor(i / 6) % 10;
    else if (op === 5) vals[0] = Math.floor(i / 6) % 4;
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
  0: "integer encoding mismatch",
  1: "string encoding mismatch",
  2: "array encoding mismatch",
  3: "map encoding mismatch",
  4: "decode edge-case mismatch",
  5: "float encoding mismatch",
};
const INVARIANTS = {
  0: "MessagePack integers use the shortest legal encoding of the signed value.",
  1: "MessagePack strings use fixstr for length <= 31 and str8 for length <= 255.",
  2: "MessagePack arrays use fixarray headers followed by encoded elements.",
  3: "MessagePack maps use fixmap headers and fixstr keys followed by encoded values.",
  4: "decode rejects reserved type bytes with DecodeError and trailing bytes with RangeError.",
  5: "MessagePack non-integer numbers encode as big-endian IEEE 754 float64 (0xcb).",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "msgpack divergence",
    violated_invariant: INVARIANTS[op] || "MessagePack codec result must match the spec.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as M from ${JSON.stringify(new URL("../../frozen/msgpack-javascript/src/index.ts", import.meta.url).pathname)};
const norm = (x, m) => Math.abs(x) % m;
const hex = (v) => Buffer.from(M.encode(v)).toString("hex");
function fmt(v) {
  if (v === null) return "null";
  if (Array.isArray(v)) return v.map(fmt).join(",");
  if (typeof v === "object") return Object.keys(v).sort().map((k) => k + "=" + fmt(v[k])).join(",");
  return String(v);
}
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
