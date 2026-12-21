cap fs

// mathjs_shadow.cy — T0-only shadow oracle for mathjs.
// Provenance: derived solely from manifests/mathjs.interface.json
// (T0 commit 164c6b0403be, no git history, no ground_truth access).
// Public exports used: createEvaluate (src/function/expression/evaluate.js),
// createRound, createGcd, createMod (src/function/arithmetic),
// createCombinations (src/function/probability/combinations.js),
// createDet (src/function/matrix/det.js).
// The host functions encode only general algebraic invariants:
// precedence/associativity, mod residue sign, factorial, half-away rounding,
// non-negative gcd, binomial coefficients, and 2x2 determinant ad-bc.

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

host fn abs_i64(x: i64) -> i64 {
    if x < 0 { return -x; }
    return x;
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
                // evaluate: arithmetic precedence, power associativity,
                // mod sign law and factorial.
                let variant = norm_idx(c, 6);
                var value = 0;
                if variant == 0 {
                    value = a + b * b;
                } else if variant == 1 {
                    value = (a + b) * b;
                } else if variant == 2 {
                    let x = norm_idx(a, 9);
                    value = -(x * x);
                } else if variant == 3 {
                    let x = norm_idx(a, 3);
                    if x == 0 { value = 2; }
                    else if x == 1 { value = 8; }
                    else { value = 512; }
                } else if variant == 4 {
                    let x = norm_idx(a, 11) - 5;
                    let y = norm_idx(b, 5) + 1;
                    var r = x % y;
                    if r > 0 && y < 0 { r = r + y; }
                    if r < 0 && y > 0 { r = r + y; }
                    value = r;
                } else {
                    let x = norm_idx(a, 8);
                    var fac = 1;
                    var k = 2;
                    while k <= x {
                        fac = fac * k;
                        k += 1;
                    }
                    value = fac;
                }
                payload = str(value);
            } else if op == 1 {
                // round: nearest integer, ties away from zero.
                let x = norm_idx(a, 401) - 200;
                let mag = abs_i64(x);
                var q = mag / 10;
                let rem = mag % 10;
                if rem * 2 >= 10 { q += 1; }
                if x < 0 { q = -q; }
                payload = str(q);
            } else if op == 2 {
                // gcd: non-negative greatest common divisor.
                var x = abs_i64(norm_idx(a, 41) - 20);
                var y = abs_i64(norm_idx(b, 41) - 20);
                while y != 0 {
                    let t = x % y;
                    x = y;
                    y = t;
                }
                payload = str(x);
            } else if op == 3 {
                // combinations(n, k) for 0 <= k <= n.
                let n = norm_idx(a, 13);
                let k = norm_idx(b, n + 1);
                var res = 1;
                var i = 1;
                while i <= k {
                    res = res * (n - k + i);
                    res = res / i;
                    i += 1;
                }
                payload = str(res);
            } else {
                // det([[a,b],[c,d]]) = ad - bc.
                let av = norm_idx(a, 11) - 5;
                let bv = norm_idx(b, 11) - 5;
                let cv = norm_idx(c, 11) - 5;
                let dv = norm_idx(d, 11) - 5;
                payload = str(av * dv - bv * cv);
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
