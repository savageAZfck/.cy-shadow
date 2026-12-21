#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as U from "/Users/adamclark/bad_apple/.cy-shadow/frozen/pdf.js/src/shared/util.js";
import * as CU from "/Users/adamclark/bad_apple/.cy-shadow/frozen/pdf.js/src/core/core_utils.js";
import * as MU from "/Users/adamclark/bad_apple/.cy-shadow/frozen/pdf.js/src/shared/murmurhash3.js";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const CH = ["A", "#", "(", "\x01", `
`, "/", "Z"], s = CH[norm(a, 7)] + CH[norm(b, 7)] + CH[norm(c, 7)] + CH[norm(d, 7)];
      return ["ok", "S:" + CU.escapePDFName(s) + ":E"];
    }
    if (op === 1) {
      const length = 8192 + norm(b, 16), byte = norm(c, 256), arr = Array(length).fill(byte), out = U.bytesToString(arr);
      return ["ok", out.length + ":" + out.charCodeAt(0) + ":" + out.charCodeAt(out.length - 1)];
    }
    if (op === 2) {
      const length = norm(a, 12) + 1, pool = [b, c, d, e, f], bytes = Array.from({ length }, (_, i) => norm(pool[i % 5], 256)), split = norm(f, length), m1 = new MU.MurmurHash3_64;
      m1.update(new Uint8Array(bytes));
      const one = m1.hexdigest(), m2 = new MU.MurmurHash3_64;
      m2.update(new Uint8Array(bytes.slice(0, split)));
      m2.update(new Uint8Array(bytes.slice(split)));
      const two = m2.hexdigest();
      return ["ok", one === two ? "1" : "0"];
    }
    if (op === 3) {
      const rot = [0, 90, 180, 270, 360, 45][norm(a, 6)], w = norm(b, 100) + 1, h = norm(c, 100) + 1;
      return ["ok", CU.getRotationMatrix(rot, w, h).join(",")];
    }
    if (op === 4) {
      const n = norm(a, 3999) + 1;
      return ["ok", CU.toRomanNumerals(n, !1)];
    }
    if (op === 5) {
      const x = norm(a, 1e5);
      return ["ok", String(CU.getSizeInBytes(x))];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [3,0,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "1,0,0,1,0,0"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
