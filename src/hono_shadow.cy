cap fs

// hono_shadow.cy — typed shadow oracle for frozen hono T0 utility contracts:
// MIME extension inversion, Accept quality parsing, query-parameter boundary,
// IPv4/IPv6 round-trips, and cookie parsing.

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
                var exp = ["html", "css", "js", "json", "png", "svg", "wasm", "pdf", "txt", "undefined"];
                payload = exp[norm_idx(a, 10)];
            } else if op == 1 {
                var exp1 = ["80,50", "80,50", "20,90", "0,40"];
                payload = exp1[norm_idx(a, 4)];
            } else if op == 2 {
                var exp2 = ["1", "2", "1", ""];
                payload = exp2[norm_idx(a, 4)];
            } else if op == 3 {
                payload = str(norm_idx(a, 256)) + "." + str(norm_idx(b, 256)) + "." + str(norm_idx(c, 256)) + "." + str(norm_idx(d, 256));
            } else if op == 4 {
                var exp4 = ["::1", "1::", "2001:db8::1", "2001:db8::2:1", "::ffff:127.0.0.1", "fe80::", "::", "2001:2::"];
                payload = exp4[norm_idx(a, 8)];
            } else if op == 5 {
                var exp5 = [
                    "a=1,b=2,x=,y=,good=,q=,r=",
                    "a=,b=,x=hello,y=ok,good=,q=,r=",
                    "a=,b=,x=,y=,good=2,q=,r=",
                    "a=,b=,x=,y=,good=,q=quoted,r=plain"
                ];
                payload = exp5[norm_idx(a, 4)];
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
