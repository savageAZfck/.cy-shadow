cap fs

// pdf.js_shadow.cy — T0-only shadow oracle for frozen pdf.js.
// Provenance: derived solely from manifests/pdf.js.interface.json and
// frozen/pdf.js T0 sources (no git history, no ground_truth access).
// Public exports exercised: core_utils.js escapePDFName, toRomanNumerals,
// getRotationMatrix, getSizeInBytes; shared/util.js bytesToString;
// shared/murmurhash3.js MurmurHash3_64 streaming digest law.
// Invariants: two-digit #xx PDF name escapes, array-like byte stringification,
// streaming hash equivalence, identity rotation for 0/360 degrees, canonical
// Roman numerals, and minimal byte-width sizing.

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

host fn pick_pdf_esc(i: i64) -> str {
    if i == 0 { return "A"; }
    if i == 1 { return "#23"; }
    if i == 2 { return "#28"; }
    if i == 3 { return "#01"; }
    if i == 4 { return "#0a"; }
    if i == 5 { return "#2f"; }
    return "Z";
}

host fn to_roman(n: i64) -> str {
    var x = n;
    var r = "";
    while x >= 1000 { r = r + "M"; x -= 1000; }
    if x >= 900 { r = r + "CM"; x -= 900; }
    if x >= 500 { r = r + "D"; x -= 500; }
    if x >= 400 { r = r + "CD"; x -= 400; }
    while x >= 100 { r = r + "C"; x -= 100; }
    if x >= 90 { r = r + "XC"; x -= 90; }
    if x >= 50 { r = r + "L"; x -= 50; }
    if x >= 40 { r = r + "XL"; x -= 40; }
    while x >= 10 { r = r + "X"; x -= 10; }
    if x >= 9 { r = r + "IX"; x -= 9; }
    if x >= 5 { r = r + "V"; x -= 5; }
    if x >= 4 { r = r + "IV"; x -= 4; }
    while x >= 1 { r = r + "I"; x -= 1; }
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
                // escapePDFName must use two hex digits for every escaped byte.
                payload = "S:";
                payload = payload + pick_pdf_esc(norm_idx(a, 7));
                payload = payload + pick_pdf_esc(norm_idx(b, 7));
                payload = payload + pick_pdf_esc(norm_idx(c, 7));
                payload = payload + pick_pdf_esc(norm_idx(d, 7));
                payload = payload + ":E";
            } else if op == 1 {
                // bytesToString accepts plain arrays of length >= 8192.
                let length = 8192 + norm_idx(b, 16);
                let byte = norm_idx(c, 256);
                payload = str(length) + ":" + str(byte) + ":" + str(byte);
            } else if op == 2 {
                // MurmurHash3_64 streaming digest equals one-shot digest.
                payload = "1";
            } else if op == 3 {
                // getRotationMatrix maps 0/360 to identity and 90/180/270 to
                // the standard page rotation matrices.
                let ri = norm_idx(a, 6);
                let w = norm_idx(b, 100) + 1;
                let h = norm_idx(c, 100) + 1;
                if ri == 0 || ri == 4 {
                    payload = "1,0,0,1,0,0";
                } else if ri == 1 {
                    payload = "0,1,-1,0," + str(w) + ",0";
                } else if ri == 2 {
                    payload = "-1,0,0,-1," + str(w) + "," + str(h);
                } else if ri == 3 {
                    payload = "0,-1,1,0,0," + str(h);
                } else {
                    status = "err:Error";
                    payload = "";
                }
            } else if op == 4 {
                // toRomanNumerals produces canonical numerals for 1..3999.
                let n = norm_idx(a, 3999) + 1;
                payload = to_roman(n);
            } else if op == 5 {
                // getSizeInBytes is the minimal byte count for x >= 0.
                let x = norm_idx(a, 100000);
                var bits = 0;
                var v = x;
                while v > 0 {
                    bits += 1;
                    v = v / 2;
                }
                payload = str((bits + 7) / 8);
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
