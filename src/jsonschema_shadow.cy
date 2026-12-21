cap fs

// jsonschema_shadow.cy — typed shadow oracle for JSON Schema validation invariants
// on the frozen jsonschema T0 snapshot: exact decimal multipleOf, evaluated
// property accounting (additionalProperties/unevaluatedProperties), JSON equality
// for uniqueItems/enum/const, and items: false.

struct CheckState { n: i64, parity: i64, acc: i64 }

rev host fn check_step(st: CheckState, k: i64) -> CheckState {
    var n = st.n;
    var parity = st.parity;
    var acc = st.acc;
    n += k;
    parity += k;
    acc += k * 3;
    return CheckState { n: n, parity: parity, acc: acc };
}

host fn norm_idx(x: i64, m: i64) -> i64 {
    var r = x % m;
    if r < 0 { r = -r; }
    return r;
}

host fn div_n(i: i64) -> i64 {
    let k = norm_idx(i, 8);
    if k == 0 { return 1; }
    if k == 1 { return 1; }
    if k == 2 { return 1; }
    if k == 3 { return 25; }
    if k == 4 { return 1; }
    if k == 5 { return 3; }
    if k == 6 { return 3; }
    return 25;
}

host fn div_d(i: i64) -> i64 {
    let k = norm_idx(i, 8);
    if k == 0 { return 10; }
    if k == 1 { return 100; }
    if k == 2 { return 1000; }
    if k == 3 { return 10; }
    if k == 4 { return 10000; }
    if k == 5 { return 1; }
    if k == 6 { return 10; }
    return 100;
}

host fn val_n(i: i64) -> i64 {
    let k = norm_idx(i, 12);
    if k == 0 { return 3; }
    if k == 1 { return 3; }
    if k == 2 { return 35; }
    if k == 3 { return 75; }
    if k == 4 { return 75; }
    if k == 5 { return 1; }
    if k == 6 { return 0; }
    if k == 7 { return -3; }
    if k == 8 { return 6; }
    if k == 9 { return 15; }
    if k == 10 { return 25; }
    return 3;
}

host fn val_d(i: i64) -> i64 {
    let k = norm_idx(i, 12);
    if k == 0 { return 10; }
    if k == 1 { return 100; }
    if k == 2 { return 100; }
    if k == 3 { return 10; }
    if k == 4 { return 10000; }
    if k == 5 { return 1; }
    if k == 6 { return 1; }
    if k == 7 { return 10; }
    if k == 8 { return 10; }
    if k == 9 { return 1; }
    if k == 10 { return 10; }
    return 10000;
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
            var valid = 0;

            if op == 0 {
                let di = norm_idx(a, 8);
                let vi = norm_idx(b, 12);
                let dn = div_n(di);
                let dd = div_d(di);
                var vn = val_n(vi);
                if vn < 0 { vn = -vn; }
                let vd = val_d(vi);
                let num = vn * dd;
                let den = vd * dn;
                if num % den == 0 { valid = 1; }
                if valid == 1 { payload = "1"; } else { payload = "0"; }
            }
            if op == 1 {
                let variant = norm_idx(a, 6);
                let ic = norm_idx(b, 6);
                var hx = 0;
                var hy = 0;
                var xi = 0;
                var yi = 0;
                if ic == 1 { hx = 1; xi = 1; }
                if ic == 2 { hy = 1; yi = 1; }
                if ic == 3 { hx = 1; xi = 1; hy = 1; yi = 1; }
                if ic == 4 { hx = 1; xi = 1; hy = 1; yi = 0; }
                if ic == 5 { hx = 1; xi = 0; }
                var ap_bool = 0;
                if norm_idx(d, 2) == 0 { ap_bool = 1; }
                let ap_kind = norm_idx(d, 3);
                if variant == 0 {
                    if ap_bool == 1 { valid = 1; }
                    else if hx == 0 && hy == 0 { valid = 1; }
                } else if variant == 1 {
                    var okx = 1;
                    var oky = 1;
                    if hx == 1 && xi == 0 { okx = 0; }
                    if hy == 1 && yi == 0 { oky = 0; }
                    if okx == 1 && oky == 1 { valid = 1; }
                } else if variant == 2 {
                    if ap_kind == 0 { valid = 1; }
                    else if ap_kind == 1 {
                        if hx == 0 && hy == 0 { valid = 1; }
                    } else {
                        var okx = 1;
                        var oky = 1;
                        if hx == 1 && xi == 0 { okx = 0; }
                        if hy == 1 && yi == 0 { oky = 0; }
                        if okx == 1 && oky == 1 { valid = 1; }
                    }
                } else if variant == 3 {
                    var xok = 1;
                    if hx == 1 && xi == 0 { xok = 0; }
                    var yok = 1;
                    if hy == 1 {
                        if ap_kind == 1 { yok = 0; }
                        else if ap_kind == 2 && yi == 0 { yok = 0; }
                    }
                    if xok == 1 && yok == 1 { valid = 1; }
                } else if variant == 4 {
                    var xok = 1;
                    if hx == 1 && xi == 0 { xok = 0; }
                    if xok == 1 { valid = 1; }
                } else {
                    if hx == 0 && hy == 0 { valid = 1; }
                }
                if valid == 1 { payload = "1"; } else { payload = "0"; }
            }
            if op == 2 {
                let k = norm_idx(a, 9);
                if k <= 3 { valid = 1; }
                if k == 6 { valid = 1; }
                if valid == 1 { payload = "1"; } else { payload = "0"; }
            }
            if op == 3 {
                let k = norm_idx(a, 8);
                if k == 4 || k == 5 { valid = 1; }
                if valid == 1 { payload = "1"; } else { payload = "0"; }
            }
            if op == 4 {
                let k = norm_idx(a, 4);
                if k == 0 || k == 2 { valid = 1; }
                if valid == 1 { payload = "1"; } else { payload = "0"; }
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
