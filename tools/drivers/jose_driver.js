#!/usr/bin/env bun
// Arm B legacy driver for frozen jose T0 base64url and JWT decode/verify.
import * as jose from "/tmp/cy_shadow_runtime/jose/src/index.ts";
import fs from "node:fs";

const norm = (x, m) => Math.abs(x) % m;
const enc = (o) => jose.base64url.encode(new TextEncoder().encode(JSON.stringify(o)));
let VERIFY_CACHE = null;

async function buildVerify() {
  const secret = new TextEncoder().encode("secret");
  const wrong = new TextEncoder().encode("wrong");
  const mk = async (payload, key, exp) => {
    let j = new jose.SignJWT(payload).setProtectedHeader({ alg: "HS256" }).setIssuedAt(1000);
    if (exp !== undefined) j = j.setExpirationTime(exp);
    return j.sign(key);
  };
  const tokens = [];
  tokens.push(await mk({ sub: "s" }, secret, 3000));
  tokens.push(await mk({ sub: "s" }, secret, 1500));
  tokens.push(await mk({ sub: "s" }, wrong, 3000));
  tokens.push(await mk({ sub: "s" }, secret, 2000));
  tokens.push(await mk({ sub: "s", nbf: 2500 }, secret, undefined));
  tokens.push(await mk({ sub: "s" }, secret, 1800));
  tokens.push(await mk({ sub: "s", nbf: 2500 }, secret, undefined));
  return { secret, tokens, now: [2000, 2000, 2000, 2000, 2000, 2000, 2000], tol: [0, 0, 0, 0, 0, 500, 600] };
}

async function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const n = norm(a, 6);
      const bytes = [b, c, d, e, f].slice(0, n).map((x) => norm(x, 256));
      return ["ok", jose.base64url.encode(new Uint8Array(bytes))];
    }
    if (op === 1) {
      const DEC = ["AQID", "AA", "AAA", "AAAA", "_-8", "+abc", "abc=", "a", "!!!!", ""];
      const s = DEC[norm(a, 10)];
      const out = jose.base64url.decode(s);
      return ["ok", Buffer.from(out).toString("hex")];
    }
    if (op === 2) {
      const toks = [
        enc({ alg: "none" }) + "." + enc({ sub: "a", n: 1 }) + ".",
        enc({ alg: "HS256", typ: "JWT" }) + "." + enc({ sub: "b", n: 2, exp: 100 }) + ".x",
        enc({ alg: "HS256" }) + "." + enc({ sub: "c", n: -3 }) + ".x",
        "abc",
        enc({ alg: "HS256" }) + "." + jose.base64url.encode(new TextEncoder().encode("notjson")) + ".x",
      ];
      const p = jose.decodeJwt(toks[norm(a, 5)]);
      return ["ok", "S:sub=" + p.sub + ",n=" + p.n + ":E"];
    }
    if (op === 3) {
      if (!VERIFY_CACHE) VERIFY_CACHE = await buildVerify();
      const vc = VERIFY_CACHE;
      const idx = norm(a, 7);
      const opts = { currentDate: new Date(vc.now[idx] * 1000) };
      if (vc.tol[idx] > 0) opts.clockTolerance = vc.tol[idx];
      const res = await jose.jwtVerify(vc.tokens[idx], vc.secret, opts);
      return ["ok", "S:sub=" + res.payload.sub + ":E"];
    }
    if (op === 4) {
      const hs = [
        { alg: "HS256", typ: "JWT" },
        { alg: "none" },
        { alg: "RS256", kid: "k1" },
        { alg: "HS512", typ: "JWT" },
        { alg: "ES256", kid: "k2" },
      ];
      const tok = enc(hs[norm(a, 5)]) + "." + enc({}) + ".x";
      const h = jose.decodeProtectedHeader(tok);
      return ["ok", "S:" + String(h.alg) + "|" + (h.typ === undefined ? "" : String(h.typ)) + ":E"];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
}

const BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 255, 256, 511, 512];

function generate(n, outPath) {
  let state = 0xC0FFEE11;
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
      vals.push(r % 100 < 75 ? BOUNDARY[(r >>> 8) % BOUNDARY.length] : ((r >>> 12) % 61) - 30);
    }
    if (op === 0) vals[0] = Math.floor(i / 5) % 6;
    else if (op === 1) vals[0] = Math.floor(i / 5) % 10;
    else if (op === 2) vals[0] = Math.floor(i / 5) % 5;
    else if (op === 3) vals[0] = Math.floor(i / 5) % 7;
    else vals[0] = Math.floor(i / 5) % 5;
    lines.push([op, ...vals].join(","));
  }
  fs.writeFileSync(outPath, lines.join("\n") + "\n");
}

async function run(manifestPath, inputsPath, outputsPath) {
  const lines = fs.readFileSync(inputsPath, "utf8").split("\n").filter((l) => l.trim().length > 0);
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    const f = lines[i].split(",").map(Number);
    const [status, payload] = await logic(f[0], f[1], f[2], f[3], f[4], f[5], f[6]);
    out.push(`L ${i} ${status} ${payload}`);
  }
  fs.writeFileSync(outputsPath, out.join("\n") + (out.length ? "\n" : ""));
}

const TITLES = {
  0: "base64url encoding mismatch",
  1: "base64url decode accepts invalid alphabet/padding",
  2: "JWT payload decoding mismatch",
  3: "JWT verification claim/time mismatch",
  4: "protected header decoding mismatch",
};
const INVARIANTS = {
  0: "base64url.encode produces unpadded RFC 4648 base64url for the input bytes.",
  1: "base64url.decode rejects non-base64url characters, padding and impossible lengths with TypeError.",
  2: "decodeJwt returns the payload claims of a compact JWS and rejects malformed tokens with JWTInvalid.",
  3: "jwtVerify enforces exp/nbf boundaries with clockTolerance and HMAC signature verification.",
  4: "decodeProtectedHeader returns the JOSE protected header fields.",
};

function describe(manifestPath, line, outPath) {
  const op = Number(line.split(",")[0]);
  fs.writeFileSync(outPath, JSON.stringify({
    title: TITLES[op] || "jose divergence",
    violated_invariant: INVARIANTS[op] || "JOSE result must match its contract.",
  }));
}

function repro(manifestPath, line, outPath, oracleStatus, oraclePayload) {
  const fields = line.split(",").map(Number);
  const code = `#!${process.execPath}
import * as jose from "/tmp/cy_shadow_runtime/jose/src/index.ts";
const norm = (x, m) => Math.abs(x) % m;
const enc = (o) => jose.base64url.encode(new TextEncoder().encode(JSON.stringify(o)));
let VERIFY_CACHE = null;
const buildVerify = ${buildVerify.toString()};
const logic = ${logic.toString()};
const fields = ${JSON.stringify(fields)};
const r = await logic(...fields);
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
else if (cmd === "run") run(process.argv[3], process.argv[4], process.argv[5]).then(() => process.exit(0));
else if (cmd === "describe") describe(process.argv[3], process.argv[4], process.argv[5]);
else if (cmd === "repro") repro(process.argv[3], process.argv[4], process.argv[5], process.argv[6] || "", process.argv[7] || "");
else { console.error("unknown command " + cmd); process.exit(2); }
