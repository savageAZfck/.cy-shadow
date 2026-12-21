cap fs

// fonttools_shadow.cy — typed shadow oracle for frozen fonttools T0 misc
// utilities: OpenType rounding, fixed-point conversion, bounding boxes,
// point-in-rectangle, affine Transform, and bit index enumeration.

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

// floor((s + 4) / 8) without relying on unsigned shifts.
host fn round_div8(s: i64) -> i64 {
    if s >= 0 {
        return (s + 4) / 8;
    }
    return -(((-s) + 3) / 8);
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
                let n = norm_idx(a, 201) - 100;
                var r = 0;
                if n >= 0 {
                    r = (n + 1) / 2;
                } else {
                    r = -((-n) / 2);
                }
                payload = "S:" + str(r) + ":E";
            } else if op == 1 {
                let bits = norm_idx(b, 9);
                let n = norm_idx(a, 101) - 50;
                var mul = 1;
                var k = 0;
                while k < bits {
                    mul = mul * 2;
                    k += 1;
                }
                let fixed = round_div8(n * mul);
                payload = "S:" + str(fixed) + ":E";
            } else if op == 2 {
                var xmin = a;
                var ymin = b;
                var xmax = a;
                var ymax = b;
                if c < xmin { xmin = c; }
                if c > xmax { xmax = c; }
                if d < ymin { ymin = d; }
                if d > ymax { ymax = d; }
                if e < xmin { xmin = e; }
                if e > xmax { xmax = e; }
                if f < ymin { ymin = f; }
                if f > ymax { ymax = f; }
                payload = "S:" + str(xmin) + ":" + str(ymin) + ":" + str(xmax) + ":" + str(ymax) + ":E";
            } else if op == 3 {
                var inside = 0;
                if c <= a && a <= e && d <= b && b <= f { inside = 1; }
                payload = str(inside);
            } else if op == 4 {
                payload = "S:" + str(a + c + e) + ":" + str(b + d + f) + ":E";
            } else if op == 5 {
                var v = norm_idx(a, 256);
                var res = "S:";
                var first = 1;
                var bit = 0;
                while v > 0 {
                    if v % 2 == 1 {
                        if first == 0 { res = res + ","; }
                        res = res + str(bit);
                        first = 0;
                    }
                    v = v / 2;
                    bit += 1;
                }
                payload = res + ":E";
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
