#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import { Liquid } from "/tmp/cy_shadow_runtime/liquidjs_dist/liquid.js";
const norm = (x, m) => Math.abs(x) % m;
const engine = new Liquid();
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const s = ["3", "-2", "abc", "", "10", "0"][norm(a, 6)], bv = norm(b, 11) - 5;
      return ["ok", engine.parseAndRenderSync("{{ s | plus: b }}", { s, b: bv })];
    }
    if (op === 1) {
      const av = norm(a, 11) - 5, bv = norm(b, 5) + 1;
      return ["ok", engine.parseAndRenderSync("{{ a | modulo: b }}", { a: av, b: bv })];
    }
    if (op === 2) {
      const s = ["", "a", "aaa", "aaaaa", "aaaaaaa"][norm(a, 5)], off = norm(c, 15) - 7, len = norm(b, 5);
      return ["ok", "S:" + engine.parseAndRenderSync("{{ s | slice: o, l }}", { s, o: off, l: len }) + ":E"];
    }
    if (op === 3) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 13) - 6);
      return ["ok", "S:" + engine.parseAndRenderSync('{{ arr | sort | join: "," }}', { arr }) + ":E"];
    }
    if (op === 4) {
      const av = norm(a, 401) - 200, p = -(norm(b, 2) + 1);
      return ["ok", engine.parseAndRenderSync("{{ a | round: p }}", { a: av, p })];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [2,2,-1,1,0,0,0];
const r = logic(...fields);
const expected = ["ok", "S::E"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
