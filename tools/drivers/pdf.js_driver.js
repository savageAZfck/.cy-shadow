#!/usr/bin/env bun
// Arm B legacy driver for frozen pdf.js T0 shared/core utility modules.
import * as U from "../../frozen/pdf.js/src/shared/util.js";
import * as CU from "../../frozen/pdf.js/src/core/core_utils.js";
import * as MU from "../../frozen/pdf.js/src/shared/murmurhash3.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const CH = ["A", "#", "(", "\u0001", "\n", "/", "Z"];
      const s = CH[norm(a, 7)] + CH[norm(b, 7)] + CH[norm(c, 7)] + CH[norm(d, 7)];
      const out = CU.escapePDFName(s);
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 1) {
      const length = 8192 + norm(b, 16);
      const byte = norm(c, 256);
      const arr = new Array(length).fill(byte);
      const out = U.bytesToString(arr);
      return ["ok", out.length + ":" + out.charCodeAt(0) + ":" + out.charCodeAt(out.length - 1)];
    }
    if (op === 2) {
      const length = norm(a, 12) + 1;
      const pool = [b, c, d, e, f];
      const bytes = Array.from({ length }, (_, i) => norm(pool[i % 5], 256));
      const split = norm(f, length);
      const m1 = new MU.MurmurHash3_64();
      m1.update(new Uint8Array(bytes));
      const one = m1.hexdigest();
      const m2 = new MU.MurmurHash3_64();
      m2.update(new Uint8Array(bytes.slice(0, split)));
      m2.update(new Uint8Array(bytes.slice(split)));
      const two = m2.hexdigest();
      return ["ok", one === two ? "1" : "0"];
    }
    if (op === 3) {
      const ROTS = [0, 90, 180, 270, 360, 45];
      const rot = ROTS[norm(a, 6)];
      const w = norm(b, 100) + 1;
      const h = norm(c, 100) + 1;
      const m = CU.getRotationMatrix(rot, w, h);
      return ["ok", m.join(",")];
    }
    if (op === 4) {
      const n = norm(a, 3999) + 1;
      return ["ok", CU.toRomanNumerals(n, false)];
    }
    if (op === 5) {
      const x = norm(a, 100000);
      return ["ok", String(CU.getSizeInBytes(x))];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37];

function generate(n, outPath) {
  let state = 0x50DF1234;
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
      vals.push(r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 101) - 50);
    }
    if (op === 0) {
      vals[0] = Math.floor(i / 6) % 7;
      vals[1] = Math.floor(i / 42) % 7;
      vals[2] = Math.floor(i / 294) % 7;
      vals[3] = Math.floor(i / 2058) % 7;
    } else if (op === 1) {
      vals[1] = Math.floor(i / 6) % 16;
      vals[2] = Math.floor(i / 96) % 256;
    } else if (op === 2) {
      vals[0] = Math.floor(i / 6) % 12;
      vals[5] = Math.floor(i / 72) % 12;
    } else if (op === 3) {
      vals[0] = Math.floor(i / 6) % 6;
      vals[1] = Math.floor(i / 36) % 100;
      vals[2] = Math.floor(i / 3600) % 100;
    } else if (op === 4) {
      vals[0] = Math.floor(i / 6) % 3999;
      vals[1] = 0;
    } else if (op === 5) {
      vals[0] = Math.floor(i / 6) % 100000;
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
  0: "escapePDFName emits unpadded single-digit hex escapes",
  1: "bytesToString rejects large plain arrays with TypeError",
  2: "MurmurHash3_64 streaming update differs from one-shot digest",
  3: "getRotationMatrix throws for identity rotations 0 and 360",
  4: "toRomanNumerals numeral formatting mismatch",
  5: "getSizeInBytes byte-width calculation mismatch",
};
const INVARIANTS = {
  0: "PDF name escaping must encode escaped bytes as two lowercase hex digits after #.",
  1: "bytesToString must accept plain arrays of byte values just like small array-like inputs.",
  2: "MurmurHash3_64 must produce the same digest whether input is supplied in one update or split updates.",
  3: "getRotationMatrix(0/360, w, h) must return the identity matrix [1,0,0,1,0,0].",
  4: "toRomanNumerals maps each integer 1..3999 to its canonical Roman numeral.",
  5: "getSizeInBytes(x) returns the minimal number of bytes needed to represent x.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "pdf.js divergence",
    violated_invariant: INVARIANTS[op] || "pdf.js utility result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const src = new URL("../../frozen/pdf.js/src/", import.meta.url).pathname;
  const code = `#!${process.execPath}
import * as U from ${JSON.stringify(src + "shared/util.js")};
import * as CU from ${JSON.stringify(src + "core/core_utils.js")};
import * as MU from ${JSON.stringify(src + "shared/murmurhash3.js")};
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
