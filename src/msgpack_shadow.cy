cap fs

// msgpack_shadow.cy — typed shadow oracle for frozen msgpack-javascript T0
// MessagePack integer/string/array/map/float encodings and decode edge cases.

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

host fn hexdig(n: i64) -> str {
    if n == 0 { return "0"; }
    if n == 1 { return "1"; }
    if n == 2 { return "2"; }
    if n == 3 { return "3"; }
    if n == 4 { return "4"; }
    if n == 5 { return "5"; }
    if n == 6 { return "6"; }
    if n == 7 { return "7"; }
    if n == 8 { return "8"; }
    if n == 9 { return "9"; }
    if n == 10 { return "a"; }
    if n == 11 { return "b"; }
    if n == 12 { return "c"; }
    if n == 13 { return "d"; }
    if n == 14 { return "e"; }
    return "f";
}

host fn hexbyte(x: i64) -> str {
    return hexdig(x / 16) + hexdig(x % 16);
}

host fn hex4(x: i64) -> str {
    return hexbyte(x / 256) + hexbyte(x % 256);
}

host fn hex8(x: i64) -> str {
    return hex4(x / 65536) + hex4(x % 65536);
}

host fn enc_int(v: i64) -> str {
    if v >= 0 {
        if v <= 127 { return hexbyte(v); }
        if v <= 255 { return "cc" + hexbyte(v); }
        if v <= 65535 { return "cd" + hex4(v); }
        if v <= 4294967295 { return "ce" + hex8(v); }
        let hi = v / 4294967296;
        let lo = v % 4294967296;
        return "cf" + hex8(hi) + hex8(lo);
    }
    if v >= -32 { return hexbyte(256 + v); }
    if v >= -128 { return "d0" + hexbyte(256 + v); }
    if v >= -32768 { return "d1" + hex4(65536 + v); }
    if v >= -2147483648 { return "d2" + hex8(4294967296 + v); }
    var lo2 = v % 4294967296;
    if lo2 < 0 { lo2 = lo2 + 4294967296; }
    var hi2 = (v - lo2) / 4294967296;
    if hi2 < 0 { hi2 = hi2 + 4294967296; }
    return "d3" + hex8(hi2) + hex8(lo2);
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
                payload = enc_int(a);
            } else if op == 1 {
                let lenv = norm_idx(a, 40);
                var res = "";
                if lenv <= 31 { res = hexbyte(160 + lenv); }
                else { res = "d9" + hexbyte(lenv); }
                var k = 0;
                while k < lenv {
                    res = res + "61";
                    k += 1;
                }
                payload = res;
            } else if op == 2 {
                let cnt = norm_idx(a, 6);
                var res = hexbyte(144 + cnt);
                var vals = [0, 0, 0, 0, 0];
                vals[0] = b;
                vals[1] = c;
                vals[2] = d;
                vals[3] = e;
                vals[4] = f;
                var k = 0;
                while k < cnt {
                    res = res + enc_int(vals[k]);
                    k += 1;
                }
                payload = res;
            } else if op == 3 {
                payload = "82a161" + enc_int(a) + "a162" + enc_int(b);
            } else if op == 4 {
                let k = norm_idx(a, 10);
                if k == 0 { payload = "S:128:E"; }
                else if k == 1 { payload = "S:-1:E"; }
                else if k == 2 { payload = "S:-33:E"; }
                else if k == 3 { payload = "S:1,2:E"; }
                else if k == 4 { payload = "S:a=1:E"; }
                else if k == 5 { payload = "S:abc:E"; }
                else if k == 6 { status = "err:DecodeError"; }
                else if k == 7 { status = "err:RangeError"; }
                else if k == 8 { payload = "S:null:E"; }
                else { payload = "S:1.5:E"; }
            } else {
                let k = norm_idx(a, 4);
                if k == 0 { payload = "cb3fe0000000000000"; }
                else if k == 1 { payload = "cb3ff8000000000000"; }
                else if k == 2 { payload = "cb4004000000000000"; }
                else { payload = "cbbff8000000000000"; }
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
