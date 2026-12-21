#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as R from "/Users/adamclark/bad_apple/.cy-shadow/frozen/remeda/src/index.ts";
import fs from "node:fs";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const len = norm(a, 6), arr = [b, c, d, e, f].slice(0, len).map((x) => norm(x, 5)), res = R.chunk(arr, d);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 1) {
      const arr = [a, b, c, d].map((x) => norm(x, 4)), other = [e, f].map((x) => norm(x, 4)), res = R.difference(arr, other);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 2) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 4)), res = R.unique(arr);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 3) {
      const min = norm(b, 4), max = min + norm(c, 4), res = R.clamp(a, { min, max });
      return ["ok", String(res)];
    }
    if (op === 4) {
      const start = norm(a, 9) - 4, end = norm(b, 9) - 4, res = R.range(start, end);
      return ["ok", JSON.stringify(res)];
    }
    if (op === 5) {
      const arr = [a, b, c, d, e].map((x) => norm(x, 13) - 6), res = R.sortBy(arr, (x) => x);
      return ["ok", JSON.stringify(res)];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [1,0,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "[]"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
