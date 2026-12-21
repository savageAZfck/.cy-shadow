cap fs

// weasyprint_shadow.cy — T0-derived oracle for pure WeasyPrint helpers:
// affine Matrix determinant/point/inverse, SVG alpha/size parsing, and CSS
// counter style rendering (numeric, alphabetic, cyclic, symbolic, additive).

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

host fn dec_str(v: i64) -> str {
    var x = v;
    var neg = 0;
    if x < 0 { neg = 1; x = -x; }
    var res = "";
    if x == 0 {
        res = "0";
    } else {
        while x > 0 {
            let d = x % 10;
            res = str(d) + res;
            x = x / 10;
        }
    }
    if neg == 1 { res = "-" + res; }
    return res;
}

host fn main() -> i64 {
    let text = read_file("/tmp/cy-shadow-work/inputs.txt");
    let lines = split(text, "\n");
    let alpha = split("a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z", ",");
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
                // determinant of [[a,b,0],[c,d,0],[e,f,1]] = a*d - b*c
                payload = str(a * d - b * c);
            } else if op == 1 {
                // transform_point(x, y) with x,y in -3..3 derived from a,b
                let x = norm_idx(a, 7) - 3;
                let y = norm_idx(b, 7) - 3;
                let rx = x * a + y * c + e;
                let ry = x * b + y * d + f;
                payload = str(rx) + "," + str(ry);
            } else if op == 2 {
                // inverse of unimodular matrix with c=0, d=1
                var aa = -1;
                if norm_idx(a, 2) == 1 { aa = 1; }
                let bb = norm_idx(b, 5) - 2;
                let ee = norm_idx(e, 11) - 5;
                let ff = norm_idx(f, 11) - 5;
                let b_out = (0 - bb) * aa;
                let e_out = (0 - ee) * aa;
                let f_out = (bb * ee - aa * ff) * aa;
                payload = str(aa) + "," + str(b_out) + ",0,1," + str(e_out) + "," + str(f_out);
            } else if op == 3 {
                // alpha_value on fixed string table, scaled by 1000
                let ai = norm_idx(a, 10);
                if ai == 0 { payload = "500"; }
                else if ai == 1 { payload = "0"; }
                else if ai == 2 { payload = "1000"; }
                else if ai == 3 { payload = "250"; }
                else if ai == 4 { payload = "250"; }
                else if ai == 5 { payload = "0"; }
                else if ai == 6 { payload = "1000"; }
                else if ai == 7 { payload = "750"; }
                else { status = "err:ValueError"; payload = ""; }
            } else if op == 4 {
                // size on fixed unit table, scaled by 1000
                let si = norm_idx(a, 9);
                let fs = norm_idx(b, 21);
                let pct = norm_idx(c, 101) + 1;
                if si == 0 { payload = "2000"; }
                else if si == 1 { payload = "96000"; }
                else if si == 2 { payload = "4000"; }
                else if si == 3 { payload = str(500 * pct); }
                else if si == 4 { payload = str(2000 * fs); }
                else if si == 5 { payload = str(2000 * fs); }
                else if si == 6 { payload = str(2000 * fs); }
                else { payload = "0"; }
            } else {
                // counter style rendering for value in -15..15
                let style = norm_idx(a, 5);
                let v = norm_idx(b, 31) - 15;
                if style == 0 {
                    payload = dec_str(v);
                } else if style == 1 {
                    if v < 1 {
                        payload = dec_str(v);
                    } else {
                        var n = v;
                        var s = "";
                        while n != 0 {
                            n -= 1;
                            let ix = n % 26;
                            s = alpha[ix] + s;
                            n = n / 26;
                        }
                        payload = s;
                    }
                } else if style == 2 {
                    var ix = (v - 1) % 3;
                    if ix < 0 { ix += 3; }
                    if ix == 0 { payload = "a"; }
                    else if ix == 1 { payload = "b"; }
                    else { payload = "c"; }
                } else if style == 3 {
                    if v < 1 {
                        payload = dec_str(v);
                    } else {
                        let ix = (v - 1) % 2;
                        let rep = (v - 1) / 2 + 1;
                        var s = "";
                        var i = 0;
                        while i < rep {
                            if ix == 0 { s = s + "*"; } else { s = s + "+"; }
                            i += 1;
                        }
                        payload = s;
                    }
                } else {
                    if v < 0 {
                        payload = dec_str(v);
                    } else if v == 0 {
                        payload = "0";
                    } else {
                        var s = "";
                        let vv = v / 5;
                        var i = 0;
                        while i < vv { s = s + "V"; i += 1; }
                        let rem = v - vv * 5;
                        i = 0;
                        while i < rem { s = s + "I"; i += 1; }
                        payload = s;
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
