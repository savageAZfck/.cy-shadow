cap fs

// liquidjs_shadow.cy — T0-only shadow oracle for liquidjs.
// Provenance: derived solely from manifests/liquidjs.interface.json
// (T0 commit 8c32ab4f42a6, no git history, no ground_truth access).
// Public exports used: src/filters/math.ts plus(v, arg), modulo(v, arg),
// round(v, arg=0); src/filters/array.ts slice(v, begin, length=1), join.
// The host functions encode only general algebraic/filter invariants:
// numeric coercion for plus, floor-modulo sign law, bounded slice extraction,
// ascending numeric sort, and half-away-from-zero decimal rounding.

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

host fn bool_to_num(i: i64) -> i64 {
    let k = norm_idx(i, 6);
    if k == 0 { return 3; }
    if k == 1 { return -2; }
    if k == 2 { return 0; }
    if k == 3 { return 0; }
    if k == 4 { return 10; }
    return 0;
}

host fn repeat_len(i: i64) -> i64 {
    let k = norm_idx(i, 5);
    if k == 0 { return 0; }
    if k == 1 { return 1; }
    if k == 2 { return 3; }
    if k == 3 { return 5; }
    return 7;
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
                // plus(v, arg): additive law after numeric coercion.
                let lv = bool_to_num(a);
                let rv = norm_idx(b, 11) - 5;
                payload = str(lv + rv);
            } else if op == 1 {
                // modulo(v, arg): floored modulo keeps sign of divisor.
                let lv = norm_idx(a, 11) - 5;
                let rv = norm_idx(b, 5) + 1;
                var rem = lv % rv;
                if rem < 0 { rem = rem + rv; }
                payload = str(rem);
            } else if op == 2 {
                // slice(v, begin, length): bounded substring; out-of-range is empty.
                let n = repeat_len(a);
                let begin = norm_idx(c, 15) - 7;
                let want = norm_idx(b, 5);
                var res = "";
                var start = begin;
                var valid = 1;
                if begin < 0 {
                    if -begin > n { valid = 0; } else { start = n + begin; }
                }
                if start >= n { valid = 0; }
                var take = want;
                if valid == 1 {
                    if start + take > n { take = n - start; }
                    var j = 0;
                    while j < take {
                        res = res + "a";
                        j += 1;
                    }
                }
                payload = "S:" + res + ":E";
            } else if op == 3 {
                // sort + join: ascending numeric ordering of five elements.
                var arr = [0, 0, 0, 0, 0];
                arr[0] = norm_idx(a, 13) - 6;
                arr[1] = norm_idx(b, 13) - 6;
                arr[2] = norm_idx(c, 13) - 6;
                arr[3] = norm_idx(d, 13) - 6;
                arr[4] = norm_idx(e, 13) - 6;
                var i = 0;
                while i < 5 {
                    var j = 0;
                    while j < 4 {
                        if arr[j] > arr[j + 1] {
                            let tmp = arr[j];
                            arr[j] = arr[j + 1];
                            arr[j + 1] = tmp;
                        }
                        j += 1;
                    }
                    i += 1;
                }
                var res = "";
                var k = 0;
                while k < 5 {
                    if k > 0 { res = res + ","; }
                    res = res + str(arr[k]);
                    k += 1;
                }
                payload = "S:" + res + ":E";
            } else {
                // round(v, arg): decimal rounding, ties away from zero.
                let v = norm_idx(a, 401) - 200;
                let places = norm_idx(b, 2) + 1;
                var scale = 10;
                if places == 2 { scale = 100; }
                var mag = v;
                if mag < 0 { mag = -mag; }
                var q = mag / scale;
                let rest = mag % scale;
                if rest * 2 >= scale { q += 1; }
                var rounded = q * scale;
                if v < 0 { rounded = -rounded; }
                payload = str(rounded);
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
