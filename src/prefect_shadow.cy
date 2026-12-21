cap fs

// prefect_shadow.cy — T0-derived oracle for pure Prefect utility contracts:
// get_from_dict key resolution, extract_instances empty results,
// flatten/unflatten roundtrip, deep_merge, set_in_dict, isiterable,
// remove_nested_keys and batched_iterable.

struct StepState { a: i64, b: i64, c: i64, d: i64, n: i64 }

rev host fn state_step(st: StepState, k: i64) -> StepState {
    var a = st.a;
    var b = st.b;
    var c = st.c;
    var d = st.d;
    var n = st.n;
    a += k;
    b -= k;
    c += 2 * k;
    d -= 2 * k;
    n += 1;
    return StepState { a: a, b: b, c: c, d: d, n: n };
}

host fn norm_idx(x: i64, m: i64) -> i64 {
    var r = x % m;
    if r < 0 { r = -r; }
    return r;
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
                // get_from_dict: resolve actual dict keys, including numeric strings
                let val = norm_idx(c, 10);
                let default = norm_idx(f, 7) - 3;
                let dmod = norm_idx(d, 3);
                if dmod == 0 || dmod == 1 {
                    // path k1.k2 exists in the generated nested dict
                    payload = str(val);
                } else {
                    // path k1.1 exists only when k2 is the literal string "1"
                    let k2_is_one = norm_idx(b, 4) == 1;
                    if k2_is_one { payload = str(val); }
                    else { payload = str(default); }
                }
            } else if op == 1 {
                // extract_instances with one type; empty match returns empty list
                let n = norm_idx(a, 4);
                let is_str = norm_idx(b, 2);
                let want_str = norm_idx(c, 2);
                var matches = 0;
                if is_str == want_str { matches = 1; }
                if matches == 1 && n > 0 {
                    payload = str(n) + ":";
                    var i = 0;
                    while i < n {
                        if i > 0 { payload = payload + ","; }
                        if is_str == 0 { payload = payload + str(i); }
                        else { payload = payload + "s"; }
                        i += 1;
                    }
                } else {
                    payload = "0:";
                }
            } else if op == 2 {
                // flatten/unflatten roundtrip must preserve the nested dict
                payload = "1";
            } else if op == 3 {
                // deep_merge overrides a.z and top.1 and preserves k1
                payload = str(norm_idx(d, 5)) + "," + str(norm_idx(e, 5)) + ",1";
            } else if op == 4 {
                // set_in_dict stores val at [p1][p2]
                payload = str(norm_idx(d, 9));
            } else if op == 5 {
                // isiterable: false for str/bytes/int, true for list/dict
                let k = norm_idx(a, 5);
                if k == 2 || k == 4 { payload = "1"; }
                else { payload = "0"; }
            } else if op == 6 {
                // remove_nested_keys removes the named key recursively
                payload = "1";
            } else {
                // batched_iterable concatenation equals input; size 0 yields no batches
                let size = norm_idx(a, 4);
                let n = norm_idx(b, 8);
                if size == 0 {
                    payload = "0:";
                } else {
                    let nb = (n + size - 1) / size;
                    payload = str(nb) + ":";
                    var i = 0;
                    while i < n {
                        if i > 0 { payload = payload + ","; }
                        payload = payload + str(i);
                        i += 1;
                    }
                }
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
