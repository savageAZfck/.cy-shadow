#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as ec from "/Users/adamclark/bad_apple/.cy-shadow/frozen/echarts/dist/echarts.js";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const d0 = norm(a, 9) - 4, span = norm(b, 6) + 1, d1 = d0 + span, r0 = norm(c, 21) - 10, k = norm(d, 7) - 3, r1 = r0 + span * k, val = d0 - 2 + norm(e, span + 5), clamp = norm(f, 2) === 1, res = ec.number.linearMap(val, [d0, d1], [r0, r1], clamp), out = Math.abs(res) < 0.000000001 ? 0 : res;
      return ["ok", String(out)];
    }
    if (op === 1) {
      const arr = [norm(a, 13) - 6, norm(b, 13) - 6, norm(c, 13) - 6, norm(d, 13) - 6, norm(e, 13) - 6];
      return ["ok", "S:" + ec.number.asc(arr).join(",") + ":E"];
    }
    if (op === 2) {
      const cs = [
        [1.005, 2],
        [2.675, 2],
        [1.25, 1],
        [2.5, 0],
        [1.234, 2],
        [0.615, 2],
        [10.075, 2],
        [0.125, 2],
        [1.235, 2],
        [1.015, 2]
      ][norm(a, 10)];
      return ["ok", String(ec.number.round(cs[0], cs[1]))];
    }
    if (op === 3) {
      const NUMS = [1234, 1234567, -1234567, 999, 1000, 1234567.89, -0.5, 0, 123456789012, 42];
      return ["ok", ec.format.addCommas(NUMS[norm(a, 10)])];
    }
    if (op === 4) {
      const STRS = ["foo-bar", "foo-bar-baz", "FOO-BAR", "hello-world-foo", "a-b", "my-var-name", "x", "", "foo-bar-baz-qux", "abc-def"], up = norm(f, 2) === 1;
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
};
const fields = [2,0,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "1.01"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
