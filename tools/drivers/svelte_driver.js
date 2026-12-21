#!/usr/bin/env bun
// Arm B legacy driver for frozen svelte T0 pure utilities and compiler helpers.
import * as S from "../../frozen/svelte/packages/svelte/src/utils.js";
import { escape_html } from "../../frozen/svelte/packages/svelte/src/escaping.js";
import { list } from "../../frozen/svelte/packages/svelte/src/compiler/utils/string.js";
import { find_matching_bracket } from "../../frozen/svelte/packages/svelte/src/compiler/phases/1-parse/utils/bracket.js";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const CH = ["&", "<", ">", "\"", "'", "a"];
      const s = CH[norm(a, 6)] + CH[norm(b, 6)] + CH[norm(c, 6)] + CH[norm(d, 6)];
      const isAttr = norm(e, 2) === 1;
      const out = escape_html(s, isAttr);
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 1) {
      const NAMES = ["br", "img", "area", "input", "div", "BR", "!DOCTYPE", "foo"];
      const out = S.is_void(NAMES[norm(a, 8)]);
      return ["ok", out ? "1" : "0"];
    }
    if (op === 2) {
      const WORDS = ["a", "bb", "ccc"];
      const n = norm(a, 4);
      const arr = [b, c, d].slice(0, n).map((x) => WORDS[norm(x, 3)]);
      const conj = norm(e, 2) === 0 ? "or" : "and";
      const out = list(arr, conj).replaceAll(" ", "_");
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 3) {
      const TPLS = ["{a+b}", "{a{b}c}", "{a / b}", "[x,y]", "(x)", "{a + b"];
      const tpl = TPLS[norm(a, 6)];
      const out = find_matching_bracket(tpl, 1, tpl[0]);
      return ["ok", out === undefined ? "-1" : String(out)];
    }
    if (op === 4) {
      const NAMES = ["READONLY", "readonly", "formnovalidate", "class", "DATA-FOO", "ismap", "defaultvalue"];
      const out = S.normalize_attribute(NAMES[norm(a, 7)]);
      return ["ok", "S:" + out + ":E"];
    }
    if (op === 5) {
      const NAMES = ["checked", "disabled", "open", "value", "readonly", "selected", "foo"];
      const out = S.is_boolean_attribute(NAMES[norm(a, 7)]);
      return ["ok", out ? "1" : "0"];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37];

function generate(n, outPath) {
  let state = 0x5EED1234;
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
      vals[0] = Math.floor(i / 6) % 6;
      vals[1] = Math.floor(i / 36) % 6;
      vals[2] = Math.floor(i / 216) % 6;
      vals[3] = Math.floor(i / 1296) % 6;
      vals[4] = Math.floor(i / 7776) % 2;
    } else if (op === 1) {
      vals[0] = Math.floor(i / 6) % 8;
    } else if (op === 2) {
      vals[0] = Math.floor(i / 6) % 4;
      vals[1] = Math.floor(i / 24) % 3;
      vals[2] = Math.floor(i / 72) % 3;
      vals[3] = Math.floor(i / 216) % 3;
      vals[4] = Math.floor(i / 648) % 2;
    } else if (op === 3) {
      vals[0] = Math.floor(i / 6) % 6;
    } else if (op === 4) {
      vals[0] = Math.floor(i / 6) % 7;
    } else if (op === 5) {
      vals[0] = Math.floor(i / 6) % 7;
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
  0: "escape_html character escaping mismatch",
  1: "is_void fails to classify mixed-case void element names",
  2: "list formats empty array as ' or undefined'",
  3: "find_matching_bracket treats division slash as a regex literal",
  4: "normalize_attribute alias normalization mismatch",
  5: "is_boolean_attribute classification mismatch",
};
const INVARIANTS = {
  0: "escape_html must escape &, <, and (in attribute mode) double quotes consistently.",
  1: "HTML void element names are case-insensitive; is_void('BR') must equal is_void('br').",
  2: "list([]) must return an empty string; non-empty lists join with conjunction.",
  3: "find_matching_bracket must ignore brackets inside strings/comments/regexes but not swallow a closing bracket after a division operator.",
  4: "normalize_attribute lowercases names and maps known HTML aliases to DOM property names.",
  5: "is_boolean_attribute returns true only for attributes in the DOM boolean attribute set.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "svelte divergence",
    violated_invariant: INVARIANTS[op] || "Svelte utility result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const src = new URL("../../frozen/svelte/packages/svelte/src/", import.meta.url).pathname;
  const code = `#!${process.execPath}
import * as S from ${JSON.stringify(src + "utils.js")};
import { escape_html } from ${JSON.stringify(src + "escaping.js")};
import { list } from ${JSON.stringify(src + "compiler/utils/string.js")};
import { find_matching_bracket } from ${JSON.stringify(src + "compiler/phases/1-parse/utils/bracket.js")};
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
