cap fs

// pypdf_shadow.cy — typed shadow oracle for frozen pypdf T0 public utility
// contracts: RectangleObject geometry/scaling, PDF version header selection,
// whitespace classification, hex colour conversion, and ASCIIHexDecode.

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

host fn pick_header(i: i64) -> str {
    if i == 0 { return "%PDF-1.3"; }
    if i == 1 { return "%PDF-1.4"; }
    if i == 2 { return "%PDF-1.5"; }
    if i == 3 { return "%PDF-1.6"; }
    if i == 4 { return "%PDF-1.7"; }
    if i == 5 { return "%PDF-2.0"; }
    return "invalid";
}

host fn ws_ok(k: i64) -> i64 {
    if k == 0 { return 1; }
    if k == 1 { return 1; }
    if k == 2 { return 1; }
    if k == 9 { return 1; }
    if k == 10 { return 1; }
    return 0;
}

host fn hex_payload(k: i64) -> str {
    if k == 0 { return "S:255:0:170:E"; }
    if k == 1 { return "S:0:255:16:E"; }
    if k == 2 { return "S:18:52:86:E"; }
    if k == 4 { return "S:0:0:0:E"; }
    if k == 5 { return "S:255:255:255:E"; }
    if k == 8 { return "S:18:52:86:E"; }
    if k == 9 { return "S:171:205:239:E"; }
    return "";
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
                let left = norm_idx(a, 41) - 20;
                let top0 = norm_idx(b, 41) - 20;
                let w = norm_idx(c, 15);
                let h = norm_idx(d, 15);
                payload = "S:" + str(w) + ":" + str(h) + ":E";
            } else if op == 1 {
                let left = norm_idx(a, 31) - 15;
                let bottom = norm_idx(b, 31) - 15;
                let right = left + norm_idx(c, 11);
                let top = bottom + norm_idx(d, 11);
                let sx = norm_idx(e, 7) - 3;
                let sy = norm_idx(f, 7) - 3;
                payload = "S:" + str(left * sx) + ":" + str(bottom * sy) + ":" + str(right * sx) + ":" + str(top * sy) + ":E";
            } else if op == 2 {
                let ia = norm_idx(a, 7);
                let ib = norm_idx(b, 7);
                if ia > 5 && ib > 5 {
                    status = "err:ValueError";
                } else {
                    var best = -1;
                    if ia <= 5 { best = ia; }
                    if ib <= 5 && ib > best { best = ib; }
                    payload = "S:" + pick_header(best) + ":E";
                }
            } else if op == 3 {
                payload = str(ws_ok(norm_idx(a, 12)));
            } else if op == 4 {
                let k = norm_idx(a, 10);
                if k == 3 || k == 6 || k == 7 {
                    status = "err:ValueError";
                } else {
                    payload = hex_payload(k);
                }
            } else if op == 5 {
                let k = norm_idx(a, 10);
                if k == 2 || k == 4 || k == 8 {
                    status = "err:AssertionError";
                } else if k == 3 || k == 9 {
                    status = "err:ValueError";
                } else if k == 0 {
                    payload = "S:48656c6c6f:E";
                } else if k == 1 {
                    payload = "S:4865:E";
                } else if k == 5 {
                    payload = "S:414243:E";
                } else if k == 6 {
                    payload = "S::E";
                } else {
                    payload = "S:00ff:E";
                }
            } else {
                status = "err:ValueError";
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
