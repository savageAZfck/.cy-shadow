#!/usr/bin/env bun
// Arm B legacy driver for frozen hono T0 pure utility semantics.
import * as urlUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/url.ts";
import * as ipUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/ipaddr.ts";
import * as cookieUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/cookie.ts";
import * as mimeUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/mime.ts";
import * as acceptsUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/helper/accepts/accepts.ts";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;

function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const EXTS = ["html", "css", "js", "json", "png", "svg", "wasm", "pdf", "txt", "bogus"];
      const ext = EXTS[norm(a, 10)];
      const mime = mimeUtil.getMimeType("file." + ext);
      const back = mimeUtil.getExtension(mime);
      return ["ok", String(back)];
    }
    if (op === 1) {
      const HEADERS = [
        "text/html; q=0.8, application/json; q=0.5",
        "text/html;q=0.8, application/json;q=0.5",
        "application/json; q=0.2, text/html; q=0.9",
        "text/css; q=0.0, image/png; q=0.4",
      ];
      const parsed = acceptsUtil.parseAccept(HEADERS[norm(a, 4)]);
      return ["ok", parsed.map((x) => Math.round(x.q * 100)).join(",")];
    }
    if (op === 2) {
      const CASES = [
        ["http://x/?foo=?bar&bar=1", "bar"],
        ["http://x/?a=1&b=2", "b"],
        ["http://x/?a=1&a=2", "a"],
        ["http://x/?k&other=1", "k"],
      ];
      const cs = CASES[norm(a, 4)];
      const r = urlUtil.getQueryParam(cs[0], cs[1]);
      return ["ok", r === undefined ? "undefined" : String(r)];
    }
    if (op === 3) {
      const oct = [norm(a, 256), norm(b, 256), norm(c, 256), norm(d, 256)].join(".");
      const out = ipUtil.convertIPv4BinaryToString(ipUtil.convertIPv4ToBinary(oct));
      return ["ok", out];
    }
    if (op === 4) {
      const ADDRS = [
        "::1",
        "1::",
        "2001:db8::1",
        "2001:db8:0:0:0:0:2:1",
        "::ffff:127.0.0.1",
        "fe80::",
        "0:0:0:0:0:0:0:0",
        "2001:2::",
      ];
      const addr = ADDRS[norm(a, 8)];
      return ["ok", ipUtil.convertIPv6BinaryToString(ipUtil.convertIPv6ToBinary(addr))];
    }
    if (op === 5) {
      const CKS = ["a=1; b=2", "x=hello; y=ok", "bad name=1; good=2", 'q="quoted"; r=plain'];
      const p = cookieUtil.parse(CKS[norm(a, 4)]);
      const keys = ["a", "b", "x", "y", "good", "q", "r"];
      return ["ok", keys.map((k) => k + "=" + (p[k] ?? "")).join(",")];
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
    const op = i % 6;
    const vals = [];
    for (let j = 0; j < 6; j++) {
      const r = nxt();
      vals.push(r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30);
    }
    if (op === 0) vals[0] = Math.floor(i / 6) % 10;
    if (op === 1) vals[0] = Math.floor(i / 6) % 4;
    if (op === 2) vals[0] = Math.floor(i / 6) % 4;
    if (op === 4) vals[0] = Math.floor(i / 6) % 8;
    if (op === 5) vals[0] = Math.floor(i / 6) % 4;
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
  0: "MIME getExtension(getMimeType(name)) round-trip mismatch",
  1: "Accept quality parameter with leading whitespace parsed as q=1",
  2: "getQueryParam optimized boundary lookup mismatch",
  3: "IPv4 binary conversion round-trip mismatch",
  4: "IPv6 normalized binary round-trip mismatch",
  5: "cookie.parse result mismatch",
};
const INVARIANTS = {
  0: "For every extension in the MIME table, getExtension(getMimeType('file.'+ext)) must return that extension.",
  1: "A media-range quality parameter must be parsed from the trimmed parameter text so '; q=0.8' gives quality 0.8.",
  2: "getQueryParam(url, key) must only match key at a real parameter boundary, not a '?' inside another value.",
  3: "Converting an IPv4 string to binary and back must preserve its four decimal octets.",
  4: "Converting a valid IPv6 address to binary and back must preserve its canonical compressed form.",
  5: "cookie.parse must decode valid cookie pairs, strip quoted values, and ignore invalid cookie names.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "hono divergence",
    violated_invariant: INVARIANTS[op] || "Hono utility result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as urlUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/url.ts";
import * as ipUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/ipaddr.ts";
import * as cookieUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/cookie.ts";
import * as mimeUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/mime.ts";
import * as acceptsUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/helper/accepts/accepts.ts";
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
