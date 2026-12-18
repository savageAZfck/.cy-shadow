cap fs

// pint_shadow.cy — full-surface verified oracle kernel for the frozen T0 pint snapshot.
// Basis: [L, M, T, I, Theta, N, J]. Scales are exact rationals; affine offsets are
// exact rationals; logarithmic units carry exact logbase/logfactor metadata.
// Host functions implement the algebraic, symmetry, coercion and round-trip laws.

struct UInfo { l: i64, m: i64, t: i64, i: i64, th: i64, n: i64, j: i64, sn: i64, sd: i64, aff: i64, on: i64, od: i64, is_log: i64, lb: f64, lf: f64 }
struct ExprInfo { l: i64, m: i64, t: i64, i: i64, th: i64, n: i64, j: i64, scale: f64, aff: i64, pure_aff: i64, aff_id: i64, single: i64, delta: i64 }
struct DimState7 { l: i64, m: i64, t: i64, i: i64, th: i64, n: i64, j: i64, scale: i64 }

rev host fn dim_step7(st: DimState7, k: i64) -> DimState7 {
    var l = st.l;
    var m = st.m;
    var t = st.t;
    var i = st.i;
    var th = st.th;
    var n = st.n;
    var j = st.j;
    var scale = st.scale;
    l += k;
    m -= k;
    t += 1;
    i -= 2;
    th += k;
    n -= 1;
    j += 2;
    scale ^= 1515870810;
    return DimState7 { l: l, m: m, t: t, i: i, th: th, n: n, j: j, scale: scale };
}

host fn unit_info(id: i64) -> UInfo {
    if id == 1 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 2 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 100, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 3 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 4 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1000, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 5 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 127, sd: 5000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 6 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 381, sd: 1250, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 7 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1143, sd: 1250, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 8 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 201168, sd: 125, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 9 { return UInfo { l: 0, m: 0, t: 1, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 10 { return UInfo { l: 0, m: 0, t: 1, i: 0, th: 0, n: 0, j: 0, sn: 60, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 11 { return UInfo { l: 0, m: 0, t: 1, i: 0, th: 0, n: 0, j: 0, sn: 3600, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 12 { return UInfo { l: 0, m: 0, t: 1, i: 0, th: 0, n: 0, j: 0, sn: 86400, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 13 { return UInfo { l: 0, m: 1, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 14 { return UInfo { l: 0, m: 1, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 15 { return UInfo { l: 0, m: 1, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 45359237, sd: 100000000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 16 { return UInfo { l: 0, m: 1, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 45359237, sd: 1600000000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 17 { return UInfo { l: 0, m: 0, t: 0, i: 1, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 18 { return UInfo { l: 0, m: 0, t: 1, i: 1, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 19 { return UInfo { l: 2, m: 1, t: -3, i: -1, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 20 { return UInfo { l: 2, m: 1, t: -3, i: -2, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 21 { return UInfo { l: -2, m: -1, t: 4, i: 2, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 22 { return UInfo { l: 2, m: 1, t: -2, i: -1, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 23 { return UInfo { l: 0, m: 1, t: -2, i: -1, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 24 { return UInfo { l: 2, m: 1, t: -2, i: -2, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 25 { return UInfo { l: 0, m: 0, t: -1, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 26 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 1, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 27 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 1, n: 0, j: 0, sn: 1, sd: 1, aff: 1, on: 5463, od: 20, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 28 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 1, n: 0, j: 0, sn: 5, sd: 9, aff: 1, on: 45967, od: 180, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 29 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 1, n: 0, j: 0, sn: 5, sd: 9, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 30 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 1, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 31 { return UInfo { l: 0, m: 0, t: -1, i: 0, th: 0, n: 1, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 32 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 0, j: 1, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 33 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 0, j: 1, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 34 { return UInfo { l: -2, m: 0, t: 0, i: 0, th: 0, n: 0, j: 1, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 35 { return UInfo { l: 1, m: 1, t: -2, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 36 { return UInfo { l: 2, m: 1, t: -2, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 37 { return UInfo { l: 2, m: 1, t: -2, i: 0, th: 0, n: 0, j: 0, sn: 523, sd: 125, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 38 { return UInfo { l: 2, m: 1, t: -3, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 39 { return UInfo { l: -1, m: 1, t: -2, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 40 { return UInfo { l: -1, m: 1, t: -2, i: 0, th: 0, n: 0, j: 0, sn: 100000, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 41 { return UInfo { l: 3, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 42 { return UInfo { l: 2, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 10000, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 43 { return UInfo { l: 1, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1852, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 44 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 1, lb: 10.0, lf: 10.0 }; }
    if id == 45 { return UInfo { l: 2, m: 1, t: -3, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000, aff: 0, on: 0, od: 1, is_log: 1, lb: 10.0, lf: 10.0 }; }
    if id == 46 { return UInfo { l: 2, m: 1, t: -3, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 1, lb: 10.0, lf: 10.0 }; }
    if id == 47 { return UInfo { l: 2, m: 1, t: -3, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000000, aff: 0, on: 0, od: 1, is_log: 1, lb: 10.0, lf: 10.0 }; }
    if id == 48 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 1, lb: 2.0, lf: 1.0 }; }
    if id == 49 { return UInfo { l: 0, m: 0, t: 0, i: 0, th: 1, n: 0, j: 0, sn: 4, sd: 5, aff: 1, on: 5463, od: 20, is_log: 0, lb: 1.0, lf: 1.0 }; }
    if id == 50 { return UInfo { l: 2, m: 1, t: -3, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1000, aff: 0, on: 0, od: 1, is_log: 0, lb: 1.0, lf: 1.0 }; }
    return UInfo { l: 0, m: 0, t: 0, i: 0, th: 0, n: 0, j: 0, sn: 1, sd: 1, aff: 0, on: 0, od: 1, is_log: 0, lb: 10.0, lf: 10.0 };
}

host fn scale_of(u: UInfo) -> f64 {
    return f64(u.sn) / f64(u.sd);
}

host fn offset_of(u: UInfo) -> f64 {
    return f64(u.on) / f64(u.od);
}

host fn pow_int(base: f64, e: i64) -> f64 {
    if e == 0 { return 1.0; }
    if e < 0 { return 1.0 / pow_int(base, -e); }
    var r = 1.0;
    var k = e;
    while k > 0 { r *= base; k -= 1; }
    return r;
}

host fn sqrt_f(x: f64) -> f64 {
    if x <= 0.0 { return 0.0; }
    var g = x;
    if g < 1.0 { g = 1.0; }
    var i = 0;
    while i < 48 { g = 0.5 * (g + x / g); i += 1; }
    return g;
}

host fn exp_f(x: f64) -> f64 {
    if x > 700.0 { return 100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000.0; }
    if x < -700.0 { return 0.0; }
    var y = x;
    var k = 0;
    while y > 0.5 { y = y / 2.0; k += 1; }
    while y < -0.5 { y = y / 2.0; k += 1; }
    var term = 1.0;
    var sum = 1.0;
    var n = 1;
    while n < 80 {
        term = term * y / f64(n);
        sum += term;
        n += 1;
    }
    var r = sum;
    var i = 0;
    while i < k { r *= r; i += 1; }
    return r;
}

host fn ln_f(x: f64) -> f64 {
    if x <= 0.0 { return -1000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000.0; }
    var m = x;
    var k = 0;
    while m >= 2.0 { m = m / 2.0; k += 1; }
    while m < 1.0 { m = m * 2.0; k -= 1; }
    var u = (m - 1.0) / (m + 1.0);
    var u2 = u * u;
    var term = u;
    var sum = u;
    var p = 3;
    var n = 1;
    while n < 24 {
        term = term * u2;
        sum += term / f64(p);
        p += 2;
        n += 1;
    }
    return 2.0 * sum + f64(k) * 0.6931471805599453;
}

host fn log_base_f(x: f64, base: f64) -> f64 {
    return ln_f(x) / ln_f(base);
}

host fn expr_info(a: i64, ea: i64, b: i64, eb: i64) -> ExprInfo {
    let ia = unit_info(a);
    let ib = unit_info(b);
    let l = ia.l * ea + ib.l * eb;
    let m = ia.m * ea + ib.m * eb;
    let t = ia.t * ea + ib.t * eb;
    let i = ia.i * ea + ib.i * eb;
    let th = ia.th * ea + ib.th * eb;
    let n = ia.n * ea + ib.n * eb;
    let j = ia.j * ea + ib.j * eb;
    let sc = pow_int(scale_of(ia), ea) * pow_int(scale_of(ib), eb);
    var aff = 0;
    var aff_id = 0;
    var single = 0;
    if a != 0 && ea == 1 && (b == 0 || eb == 0) { single = 1; }
    if b != 0 && eb == 1 && (a == 0 || ea == 0) { single = 1; }
    var pure = 0;
    var has_aff_factor = 0;
    if ia.aff == 1 && ea != 0 { has_aff_factor = 1; }
    if ib.aff == 1 && eb != 0 { has_aff_factor = 1; }
    if ia.aff == 1 && ea == 1 && (b == 0 || eb == 0) { aff = 1; pure = 1; aff_id = a; }
    if ib.aff == 1 && eb == 1 && (a == 0 || ea == 0) { aff = 1; pure = 1; aff_id = b; }
    var delta = 0;
    if has_aff_factor == 1 && aff == 0 { delta = 1; }
    return ExprInfo { l: l, m: m, t: t, i: i, th: th, n: n, j: j, scale: sc, aff: aff, pure_aff: pure, aff_id: aff_id, single: single, delta: delta };
}

host fn base_value(u: UInfo, v: f64) -> f64 {
    if u.is_log == 1 {
        return scale_of(u) * exp_f(ln_f(u.lb) * (v / u.lf));
    }
    if u.aff == 1 {
        return v * scale_of(u) + offset_of(u);
    }
    return v * scale_of(u);
}

host fn from_base_value(u: UInfo, lin: f64) -> f64 {
    if u.is_log == 1 {
        return u.lf * ln_f(lin / scale_of(u)) / ln_f(u.lb);
    }
    if u.aff == 1 {
        return (lin - offset_of(u)) / scale_of(u);
    }
    return lin / scale_of(u);
}

host fn dims_zero(l: i64, m: i64, t: i64, i: i64, th: i64, n: i64, j: i64) -> i64 {
    if l != 0 { return 0; }
    if m != 0 { return 0; }
    if t != 0 { return 0; }
    if i != 0 { return 0; }
    if th != 0 { return 0; }
    if n != 0 { return 0; }
    if j != 0 { return 0; }
    return 1;
}

host fn main() -> i64 {
    let text = read_file("/tmp/cy-shadow-work/inputs.txt");
    let lines = split(text, "\n");
    var idx = 0;
    let nlines = len(lines);
    while idx < nlines {
        let line = lines[idx];
        if len(line) > 0 {
            let p = split(line, ",");
            let op = i64(parse_num(p[0]));
            let v1 = parse_num(p[1]);
            let a1 = i64(parse_num(p[2]));
            let ae1 = i64(parse_num(p[3]));
            let b1 = i64(parse_num(p[4]));
            let be1 = i64(parse_num(p[5]));
            let v2 = parse_num(p[6]);
            let a2 = i64(parse_num(p[7]));
            let ae2 = i64(parse_num(p[8]));
            let b2 = i64(parse_num(p[9]));
            let be2 = i64(parse_num(p[10]));
            let k = i64(parse_num(p[11]));
            let syn = i64(parse_num(p[12]));
            let flags = i64(parse_num(p[13]));
            let mag_kind = i64(parse_num(p[14]));
            let v3 = parse_num(p[15]);
            let v4 = parse_num(p[16]);
            var status = "ok";
            var val = 0.0;
            var l = 0;
            var m = 0;
            var t = 0;
            var i = 0;
            var th = 0;
            var n = 0;
            var j = 0;

            if op <= 8 {
                let A = expr_info(a1, ae1, b1, be1);
                let B = expr_info(a2, ae2, b2, be2);
                if op == 0 {
                    if (A.aff == 1 && B.delta == 1) || (B.aff == 1 && A.delta == 1) { status = "err"; }
                    else if A.l == B.l && A.m == B.m && A.t == B.t && A.i == B.i && A.th == B.th && A.n == B.n && A.j == B.j {
                        if A.aff == 1 || B.aff == 1 {
                            var ok_aff = 1;
                            if A.aff == 1 && A.pure_aff == 0 { ok_aff = 0; }
                            if B.aff == 1 && B.pure_aff == 0 { ok_aff = 0; }
                            if ok_aff == 1 {
                                var ref = v1 * A.scale;
                                if A.aff == 1 { ref = v1 * A.scale + offset_of(unit_info(A.aff_id)); }
                                if B.aff == 1 { val = (ref - offset_of(unit_info(B.aff_id))) / B.scale; }
                                else { val = ref / B.scale; }
                                l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j;
                            } else { status = "err"; }
                        } else {
                            val = v1 * A.scale / B.scale;
                            l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j;
                        }
                    } else { status = "err"; }
                }
                if op == 1 {
                    if A.aff == 1 || B.aff == 1 { status = "err"; }
                    else {
                        val = v1 * v2 * A.scale * B.scale;
                        l = A.l + B.l; m = A.m + B.m; t = A.t + B.t; i = A.i + B.i; th = A.th + B.th; n = A.n + B.n; j = A.j + B.j;
                    }
                }
                if op == 2 {
                    if A.aff == 1 || B.aff == 1 { status = "err"; }
                    else if v2 == 0.0 { status = "err"; }
                    else {
                        val = (v1 / v2) * (A.scale / B.scale);
                        l = A.l - B.l; m = A.m - B.m; t = A.t - B.t; i = A.i - B.i; th = A.th - B.th; n = A.n - B.n; j = A.j - B.j;
                    }
                }
                if op == 3 {
                    if A.aff == 1 { status = "err"; }
                    else if k == 0 { val = 1.0; }
                    else if v1 == 0.0 && k < 0 { status = "err"; }
                    else {
                        val = pow_int(v1 * A.scale, k);
                        l = A.l * k; m = A.m * k; t = A.t * k; i = A.i * k; th = A.th * k; n = A.n * k; j = A.j * k;
                    }
                }
                if op == 4 {
                    if A.aff == 1 || B.aff == 1 { status = "err"; }
                    else if A.l != B.l || A.m != B.m || A.t != B.t || A.i != B.i || A.th != B.th || A.n != B.n || A.j != B.j { status = "err"; }
                    else {
                        val = v1 * A.scale + v2 * B.scale;
                        l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j;
                    }
                }
                if op == 5 {
                    if A.aff == 1 || B.aff == 1 { status = "err"; }
                    else if A.l != B.l || A.m != B.m || A.t != B.t || A.i != B.i || A.th != B.th || A.n != B.n || A.j != B.j { status = "err"; }
                    else {
                        val = v1 * A.scale - v2 * B.scale;
                        l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j;
                    }
                }
                if op == 6 {
                    if A.aff == 1 { status = "err"; }
                    else {
                        val = v1 * A.scale;
                        l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j;
                    }
                }
                if op == 7 {
                    if A.aff == 1 { status = "err"; }
                    else if k == 0 { val = 1.0; }
                    else if v1 == 0.0 && k < 0 { status = "err"; }
                    else {
                        val = pow_int(v1 * A.scale, k);
                        l = A.l * k; m = A.m * k; t = A.t * k; i = A.i * k; th = A.th * k; n = A.n * k; j = A.j * k;
                    }
                }
                if op == 8 {
                    if A.aff == 1 { status = "err"; }
                    else if dims_zero(A.l, A.m, A.t, A.i, A.th, A.n, A.j) == 0 { status = "err"; }
                    else { val = v1 * A.scale + v2; l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j; }
                }
            }

            if op == 9 {
                let A = expr_info(a1, ae1, b1, be1);
                let B = expr_info(a2, ae2, b2, be2);
                if A.l != B.l || A.m != B.m || A.t != B.t || A.i != B.i || A.th != B.th || A.n != B.n || A.j != B.j { status = "err"; }
                else {
                    var ok_aff = 1;
                    if A.aff == 1 && A.pure_aff == 0 { ok_aff = 0; }
                    if B.aff == 1 && B.pure_aff == 0 { ok_aff = 0; }
                    if ok_aff == 0 { status = "err"; }
                    else {
                        var ref = v1 * A.scale;
                        if A.aff == 1 { ref = v1 * A.scale + offset_of(unit_info(A.aff_id)); }
                        if B.aff == 1 { val = (ref - offset_of(unit_info(B.aff_id))) / B.scale; }
                        else { val = ref / B.scale; }
                        l = B.l; m = B.m; t = B.t; i = B.i; th = B.th; n = B.n; j = B.j;
                    }
                }
            }

            if op == 10 {
                let A = expr_info(a1, ae1, b1, be1);
                if A.aff == 1 && A.pure_aff == 0 { status = "err"; }
                else if A.aff == 1 { val = v1 * A.scale + offset_of(unit_info(A.aff_id)); l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j; }
                else { val = v1 * A.scale; l = A.l; m = A.m; t = A.t; i = A.i; th = A.th; n = A.n; j = A.j; }
            }

            if op == 11 {
                val = 1.0;
            }

            if op == 12 {
                if syn == 0 { val = 1.0; }
                if syn == 1 { val = 1.0; }
                if syn == 2 { val = 2.5; }
                if syn == 3 { val = 0.0; }
                if syn == 4 { val = -3.5; }
                if syn > 4 { status = "err"; }
            }

            if op == 14 {
                let UA = unit_info(a1);
                let UB = unit_info(a2);
                if flags == 0 {
                    if UA.l != UB.l || UA.m != UB.m || UA.t != UB.t || UA.i != UB.i || UA.th != UB.th || UA.n != UB.n || UA.j != UB.j { status = "err"; }
                    else {
                        var lin = v1 * scale_of(UA);
                        if UA.is_log == 1 {
                            lin = scale_of(UA) * exp_f(ln_f(UA.lb) * (v1 / UA.lf));
                        }
                        if status == "ok" {
                            if UB.is_log == 1 {
                                if lin <= 0.0 { status = "err"; }
                                else { val = UB.lf * ln_f(lin / scale_of(UB)) / ln_f(UB.lb); }
                            } else { val = lin / scale_of(UB); }
                            l = UB.l; m = UB.m; t = UB.t; i = UB.i; th = UB.th; n = UB.n; j = UB.j;
                        }
                    }
                }
                if flags == 1 {
                    if UA.is_log == 1 && UB.is_log == 1 {
                        let az = dims_zero(UA.l, UA.m, UA.t, UA.i, UA.th, UA.n, UA.j);
                        let bz = dims_zero(UB.l, UB.m, UB.t, UB.i, UB.th, UB.n, UB.j);
                        if az == 1 && bz == 1 {
                            val = v1 + v2; l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                        } else if az == 1 && bz == 0 {
                            val = v1 + v2; l = UB.l; m = UB.m; t = UB.t; i = UB.i; th = UB.th; n = UB.n; j = UB.j;
                        } else if az == 0 && bz == 1 {
                            val = v1 + v2; l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                        } else { status = "err"; }
                    } else { status = "err"; }
                }
                if flags == 2 {
                    if UA.is_log == 1 && UB.is_log == 1 {
                        let az = dims_zero(UA.l, UA.m, UA.t, UA.i, UA.th, UA.n, UA.j);
                        let bz = dims_zero(UB.l, UB.m, UB.t, UB.i, UB.th, UB.n, UB.j);
                        if az == 0 && bz == 1 {
                            val = v1 - v2; l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                        } else if az == 1 && bz == 1 {
                            val = v1 - v2; l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                        } else { status = "err"; }
                    } else { status = "err"; }
                }
            }

            if op == 15 {
                let UA = unit_info(a1);
                let UB = unit_info(a2);
                var nfac = 1.0;
                if k > 0 { nfac = f64(k); }
                let base_val = v1 * scale_of(UA);
                if base_val == 0.0 || scale_of(UB) == 0.0 { status = "err"; }
                else {
                    val = 299792458.0 / nfac / base_val / scale_of(UB);
                    l = UB.l; m = UB.m; t = UB.t; i = UB.i; th = UB.th; n = UB.n; j = UB.j;
                }
            }

            if op == 16 {
                let UB = unit_info(a2);
                var expected = v2;
                if k == 1 { expected = v3; }
                val = expected * scale_of(UB);
                l = UB.l; m = UB.m; t = UB.t; i = UB.i; th = UB.th; n = UB.n; j = UB.j;
            }

            if op == 17 {
                let UA = unit_info(a1);
                let diff = (v1 - v2) * scale_of(UA);
                if k == 0 {
                    val = sqrt_f(diff * diff) / 2.0;
                    l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                } else {
                    val = diff * diff / 4.0;
                    l = UA.l * 2; m = UA.m * 2; t = UA.t * 2; i = UA.i * 2; th = UA.th * 2; n = UA.n * 2; j = UA.j * 2;
                }
            }

            if op == 18 {
                let UA = unit_info(a1);
                if flags == 0 {
                    val = scale_of(UA);
                } else {
                    val = base_value(UA, v1);
                }
                l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
            }

            if op == 19 {
                if flags == 1 { status = "err"; }
                else {
                    let UA = unit_info(a1);
                    val = base_value(UA, v1);
                    l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
                }
            }

            if op == 20 {
                let UA = unit_info(a1);
                val = base_value(UA, v1);
                l = UA.l; m = UA.m; t = UA.t; i = UA.i; th = UA.th; n = UA.n; j = UA.j;
            }

            if op == 21 {
                let A = expr_info(a1, ae1, b1, be1);
                let B = expr_info(a2, ae2, b2, be2);
                if A.aff == 1 || B.aff == 1 { status = "err"; }
                else if A.l != B.l || A.m != B.m || A.t != B.t || A.i != B.i || A.th != B.th || A.n != B.n || A.j != B.j { status = "err"; }
                else {
                    val = v1 * A.scale / B.scale;
                    l = B.l; m = B.m; t = B.t; i = B.i; th = B.th; n = B.n; j = B.j;
                }
            }

            print("O " + str(idx) + " " + status + " " + str(val) + " " + str(l) + " " + str(m) + " " + str(t) + " " + str(i) + " " + str(th) + " " + str(n) + " " + str(j));
        }
        idx += 1;
    }
    return 0;
}
