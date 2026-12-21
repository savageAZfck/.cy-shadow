cap fs

// svelte_shadow.cy — T0-only shadow oracle for frozen svelte.
// Provenance: derived solely from manifests/svelte.interface.json and
// frozen/svelte T0 sources (no git history, no ground_truth access).
// Public exports exercised: utils.js is_void, normalize_attribute,
// is_boolean_attribute; escaping.js escape_html; compiler/utils/string.js list;
// compiler/phases/1-parse/utils/bracket.js find_matching_bracket.
// Invariants: case-insensitive HTML element classification, HTML escaping,
// list formatting, bracket matching with division operators, attribute
// alias normalization, and boolean attribute classification.

struct StepState { a: i64, b: i64, n: i64 }

rev host fn state_step(st: StepState, k: i64) -> StepState {
    var a = st.a;
    var b = st.b;
    var n = st.n;
    a += k;
    b -= k;
    n += 1;
    return StepState { a: a, b: b, n: n };
}

host fn norm_idx(x: i64, m: i64) -> i64 {
    var r = x % m;
    if r < 0 { r = -r; }
    return r;
}

host fn esc_chunk(k: i64, attr: i64) -> str {
    if k == 0 { return "&amp;"; }
    if k == 1 { return "&lt;"; }
    if k == 2 { return ">"; }
    if k == 3 {
        if attr == 1 { return "&quot;"; }
        return "\"";
    }
    if k == 4 { return "'"; }
    return "a";
}

host fn void_expected(k: i64) -> i64 {
    if k <= 3 { return 1; }
    if k == 5 { return 1; }
    if k == 6 { return 1; }
    return 0;
}

host fn pick_word(i: i64) -> str {
    let k = norm_idx(i, 3);
    if k == 0 { return "a"; }
    if k == 1 { return "bb"; }
    return "ccc";
}

host fn pick_conj(i: i64) -> str {
    if norm_idx(i, 2) == 0 { return "or"; }
    return "and";
}

host fn pick_tpl(i: i64) -> str {
    if i == 0 { return "{a+b}"; }
    if i == 1 { return "{a{b}c}"; }
    if i == 2 { return "{a / b}"; }
    if i == 3 { return "[x,y]"; }
    if i == 4 { return "(x)"; }
    return "{a + b";
}

host fn tpl_expected(i: i64) -> i64 {
    if i == 0 { return 4; }
    if i == 1 { return 6; }
    if i == 2 { return 6; }
    if i == 3 { return 4; }
    if i == 4 { return 2; }
    return -1;
}

host fn attr_expected(i: i64) -> str {
    if i == 0 { return "readOnly"; }
    if i == 1 { return "readOnly"; }
    if i == 2 { return "formNoValidate"; }
    if i == 3 { return "class"; }
    if i == 4 { return "data-foo"; }
    if i == 5 { return "isMap"; }
    return "defaultValue";
}

host fn bool_attr_expected(i: i64) -> i64 {
    if i == 0 { return 1; }
    if i == 1 { return 1; }
    if i == 2 { return 1; }
    if i == 3 { return 0; }
    if i == 4 { return 1; }
    if i == 5 { return 1; }
    return 0;
}

host fn main() -> i64 {
    let text = read_file("/tmp/cy-shadow-work/inputs.txt");
    let lines = split(text, "\n");
    var idx = 0;
    var oi = 0;
    let nlines = len(lines);
    while idx < nlines {
        let line = lines[idx];
        if len(line) > 0 {
            let p = split(line, ",");
            let op = i64(parse_num(p[0]));
            let a = i64(parse_num(p[1]));
            let b = i64(parse_num(p[2]));
            let c = i64(parse_num(p[3]));
            let d = i64(parse_num(p[4]));
            let e = i64(parse_num(p[5]));
            let f = i64(parse_num(p[6]));
            var status = "ok";
            var payload = "";

            if op == 0 {
                // escape_html(str, is_attr): &, <, and " escape as entities.
                let attr = norm_idx(e, 2);
                payload = "S:";
                payload = payload + esc_chunk(norm_idx(a, 6), attr);
                payload = payload + esc_chunk(norm_idx(b, 6), attr);
                payload = payload + esc_chunk(norm_idx(c, 6), attr);
                payload = payload + esc_chunk(norm_idx(d, 6), attr);
                payload = payload + ":E";
            } else if op == 1 {
                // is_void is case-insensitive for HTML element names.
                payload = str(void_expected(norm_idx(a, 8)));
            } else if op == 2 {
                // list(strings, conjunction) joins words and returns empty for [].
                let n = norm_idx(a, 4);
                let w0 = pick_word(b);
                let w1 = pick_word(c);
                let w2 = pick_word(d);
                let conj = pick_conj(e);
                if n == 0 {
                    payload = "S::E";
                } else if n == 1 {
                    payload = "S:" + w0 + ":E";
                } else if n == 2 {
                    payload = "S:" + w0 + "_" + conj + "_" + w1 + ":E";
                } else {
                    payload = "S:" + w0 + ",_" + w1 + "_" + conj + "_" + w2 + ":E";
                }
            } else if op == 3 {
                // find_matching_bracket must not treat a division slash as regex.
                payload = str(tpl_expected(norm_idx(a, 6)));
            } else if op == 4 {
                // normalize_attribute lowercases and applies canonical aliases.
                payload = "S:" + attr_expected(norm_idx(a, 7)) + ":E";
            } else if op == 5 {
                // is_boolean_attribute recognizes HTML boolean attributes only.
                payload = str(bool_attr_expected(norm_idx(a, 7)));
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
