#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as jose from "/tmp/cy_shadow_runtime/jose/src/index.ts";
const norm = (x, m) => Math.abs(x) % m;
const enc = (o) => jose.base64url.encode(new TextEncoder().encode(JSON.stringify(o)));
let VERIFY_CACHE = null;
const buildVerify = async function buildVerify() {
  const secret = new TextEncoder().encode("secret"), wrong = new TextEncoder().encode("wrong"), mk = async (payload, key, exp) => {
    let j = new jose.SignJWT(payload).setProtectedHeader({ alg: "HS256" }).setIssuedAt(1000);
    if (exp !== void 0)
      j = j.setExpirationTime(exp);
    return j.sign(key);
  }, tokens = [];
  tokens.push(await mk({ sub: "s" }, secret, 3000));
  tokens.push(await mk({ sub: "s" }, secret, 1500));
  tokens.push(await mk({ sub: "s" }, wrong, 3000));
  tokens.push(await mk({ sub: "s" }, secret, 2000));
  tokens.push(await mk({ sub: "s", nbf: 2500 }, secret, void 0));
  tokens.push(await mk({ sub: "s" }, secret, 1800));
  tokens.push(await mk({ sub: "s", nbf: 2500 }, secret, void 0));
  return { secret, tokens, now: [2000, 2000, 2000, 2000, 2000, 2000, 2000], tol: [0, 0, 0, 0, 0, 500, 600] };
};
const logic = async function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const n = norm(a, 6), bytes = [b, c, d, e, f].slice(0, n).map((x) => norm(x, 256));
      return ["ok", jose.base64url.encode(new Uint8Array(bytes))];
    }
    if (op === 1) {
      const s = ["AQID", "AA", "AAA", "AAAA", "_-8", "+abc", "abc=", "a", "!!!!", ""][norm(a, 10)], out = jose.base64url.decode(s);
      return ["ok", Buffer.from(out).toString("hex")];
    }
    if (op === 2) {
      const toks = [
        enc({ alg: "none" }) + "." + enc({ sub: "a", n: 1 }) + ".",
        enc({ alg: "HS256", typ: "JWT" }) + "." + enc({ sub: "b", n: 2, exp: 100 }) + ".x",
        enc({ alg: "HS256" }) + "." + enc({ sub: "c", n: -3 }) + ".x",
        "abc",
        enc({ alg: "HS256" }) + "." + jose.base64url.encode(new TextEncoder().encode("notjson")) + ".x"
      ], p = jose.decodeJwt(toks[norm(a, 5)]);
      return ["ok", "S:sub=" + p.sub + ",n=" + p.n + ":E"];
    }
    if (op === 3) {
      if (!VERIFY_CACHE)
        VERIFY_CACHE = await buildVerify();
      const vc = VERIFY_CACHE, idx = norm(a, 7), opts = { currentDate: new Date(vc.now[idx] * 1000) };
      if (vc.tol[idx] > 0)
        opts.clockTolerance = vc.tol[idx];
      return ["ok", "S:sub=" + (await jose.jwtVerify(vc.tokens[idx], vc.secret, opts)).payload.sub + ":E"];
    }
    if (op === 4) {
      const tok = enc([
        { alg: "HS256", typ: "JWT" },
        { alg: "none" },
        { alg: "RS256", kid: "k1" },
        { alg: "HS512", typ: "JWT" },
        { alg: "ES256", kid: "k2" }
      ][norm(a, 5)]) + "." + enc({}) + ".x", h = jose.decodeProtectedHeader(tok);
      return ["ok", "S:" + String(h.alg) + "|" + (h.typ === void 0 ? "" : String(h.typ)) + ":E"];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [1,5,0,0,0,0,0];
const r = await logic(...fields);
const expected = ["err:TypeError", ""];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
