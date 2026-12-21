#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as S from "/Users/adamclark/bad_apple/.cy-shadow/frozen/svelte/packages/svelte/src/utils.js";
import { escape_html } from "/Users/adamclark/bad_apple/.cy-shadow/frozen/svelte/packages/svelte/src/escaping.js";
import { list } from "/Users/adamclark/bad_apple/.cy-shadow/frozen/svelte/packages/svelte/src/compiler/utils/string.js";
import { find_matching_bracket } from "/Users/adamclark/bad_apple/.cy-shadow/frozen/svelte/packages/svelte/src/compiler/phases/1-parse/utils/bracket.js";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const CH = ["&", "<", ">", '"', "'", "a"], s = CH[norm(a, 6)] + CH[norm(b, 6)] + CH[norm(c, 6)] + CH[norm(d, 6)], isAttr = norm(e, 2) === 1;
      return ["ok", "S:" + escape_html(s, isAttr) + ":E"];
    }
    if (op === 1) {
      const NAMES = ["br", "img", "area", "input", "div", "BR", "!DOCTYPE", "foo"];
      return ["ok", S.is_void(NAMES[norm(a, 8)]) ? "1" : "0"];
    }
    if (op === 2) {
      const WORDS = ["a", "bb", "ccc"], n = norm(a, 4), arr = [b, c, d].slice(0, n).map((x) => WORDS[norm(x, 3)]), conj = norm(e, 2) === 0 ? "or" : "and";
      return ["ok", "S:" + list(arr, conj).replaceAll(" ", "_") + ":E"];
    }
    if (op === 3) {
      const tpl = ["{a+b}", "{a{b}c}", "{a / b}", "[x,y]", "(x)", "{a + b"][norm(a, 6)], out = find_matching_bracket(tpl, 1, tpl[0]);
      return ["ok", out === void 0 ? "-1" : String(out)];
    }
    if (op === 4) {
      const NAMES = ["READONLY", "readonly", "formnovalidate", "class", "DATA-FOO", "ismap", "defaultvalue"];
      return ["ok", "S:" + S.normalize_attribute(NAMES[norm(a, 7)]) + ":E"];
    }
    if (op === 5) {
      const NAMES = ["checked", "disabled", "open", "value", "readonly", "selected", "foo"];
      return ["ok", S.is_boolean_attribute(NAMES[norm(a, 7)]) ? "1" : "0"];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [2,0,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "S::E"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
