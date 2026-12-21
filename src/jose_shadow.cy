cap fs

// jose_shadow.cy — typed shadow oracle for frozen jose T0 base64url encoding,
// JWT decode/verify outcomes, and protected header decoding laws.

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

host fn b64c(i: i64) -> str {
    if i < 26 { return "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]; }
    if i < 52 { return "abcdefghijklmnopqrstuvwxyz"[i - 26]; }
    if i < 62 { return "0123456789"[i - 52]; }
    if i == 62 { return "-"; }
    return "_";
}

host fn enc1(b0: i64) -> str {
    let c0 = b0 / 4;
    let c1 = (b0 % 4) * 16;
    return b64c(c0) + b64c(c1);
}

host fn enc2(b0: i64, b1: i64) -> str {
    let c0 = b0 / 4;
    let c1 = (b0 % 4) * 16 + b1 / 16;
    let c2 = (b1 % 16) * 4;
    return b64c(c0) + b64c(c1) + b64c(c2);
}

host fn enc3(b0: i64, b1: i64, b2: i64) -> str {
    let c0 = b0 / 4;
    let c1 = (b0 % 4) * 16 + b1 / 16;
    let c2 = (b1 % 16) * 4 + b2 / 64;
    let c3 = b2 % 64;
    return b64c(c0) + b64c(c1) + b64c(c2) + b64c(c3);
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
                let n = norm_idx(a, 6);
                let b0 = norm_idx(b, 256);
                let b1 = norm_idx(c, 256);
                let b2 = norm_idx(d, 256);
                let b3 = norm_idx(e, 256);
                let b4 = norm_idx(f, 256);
                if n == 0 { payload = ""; }
                else if n == 1 { payload = enc1(b0); }
                else if n == 2 { payload = enc2(b0, b1); }
                else if n == 3 { payload = enc3(b0, b1, b2); }
                else if n == 4 { payload = enc3(b0, b1, b2) + enc1(b3); }
                else { payload = enc3(b0, b1, b2) + enc2(b3, b4); }
            } else if op == 1 {
                let k = norm_idx(a, 10);
                if k == 0 { payload = "010203"; }
                else if k == 1 { payload = "00"; }
                else if k == 2 { payload = "0000"; }
                else if k == 3 { payload = "000000"; }
                else if k == 4 { payload = "ffef"; }
                else if k == 5 { status = "err:TypeError"; }
                else if k == 6 { status = "err:TypeError"; }
                else if k == 7 { status = "err:TypeError"; }
                else if k == 8 { status = "err:TypeError"; }
                else { payload = ""; }
            } else if op == 2 {
                let k = norm_idx(a, 5);
                if k == 0 { payload = "S:sub=a,n=1:E"; }
                else if k == 1 { payload = "S:sub=b,n=2:E"; }
                else if k == 2 { payload = "S:sub=c,n=-3:E"; }
                else { status = "err:JWTInvalid"; }
            } else if op == 3 {
                let k = norm_idx(a, 7);
                if k == 0 || k == 5 || k == 6 { payload = "S:sub=s:E"; }
                else if k == 1 || k == 3 { status = "err:JWTExpired"; }
                else if k == 2 { status = "err:JWSSignatureVerificationFailed"; }
                else { status = "err:JWTClaimValidationFailed"; }
            } else {
                let k = norm_idx(a, 5);
                if k == 0 { payload = "S:HS256|JWT:E"; }
                else if k == 1 { payload = "S:none|:E"; }
                else if k == 2 { payload = "S:RS256|:E"; }
                else if k == 3 { payload = "S:HS512|JWT:E"; }
                else { payload = "S:ES256|:E"; }
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
