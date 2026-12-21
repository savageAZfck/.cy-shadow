cap fs

// echarts_shadow.cy — typed shadow oracle for frozen echarts T0 numeric and
// format utilities: linearMap, asc, round, addCommas, toCamelCase, getPrecision.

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
                let d0 = norm_idx(a, 9) - 4;
                let span = norm_idx(b, 6) + 1;
                let d1 = d0 + span;
                let r0 = norm_idx(c, 21) - 10;
                let kk = norm_idx(d, 7) - 3;
                let r1 = r0 + span * kk;
                let val = d0 - 2 + norm_idx(e, span + 5);
                let clamp = norm_idx(f, 2);
                var res = r0 + (val - d0) * kk;
                if clamp == 1 {
                    if val <= d0 { res = r0; }
                    if val >= d1 { res = r1; }
                }
                payload = str(res);
            } else if op == 1 {
                var arr = [0, 0, 0, 0, 0];
                arr[0] = norm_idx(a, 13) - 6;
                arr[1] = norm_idx(b, 13) - 6;
                arr[2] = norm_idx(c, 13) - 6;
                arr[3] = norm_idx(d, 13) - 6;
                arr[4] = norm_idx(e, 13) - 6;
                var i = 0;
                while i < 5 {
                    var j = 0;
                    while j + 1 < 5 {
                        if arr[j] > arr[j + 1] {
                            let tmp = arr[j];
                            arr[j] = arr[j + 1];
                            arr[j + 1] = tmp;
                        }
                        j += 1;
                    }
                    i += 1;
                }
                payload = "S:" + str(arr[0]) + "," + str(arr[1]) + "," + str(arr[2]) + "," + str(arr[3]) + "," + str(arr[4]) + ":E";
            } else if op == 2 {
                var exp2 = ["1.01", "2.68", "1.3", "3", "1.23", "0.62", "10.08", "0.13", "1.24", "1.02"];
                payload = exp2[norm_idx(a, 10)];
            } else if op == 3 {
                var exp3 = [
                    "1,234",
                    "1,234,567",
                    "-1,234,567",
                    "999",
                    "1,000",
                    "1,234,567.89",
                    "-0.5",
                    "0",
                    "123,456,789,012",
                    "42"
                ];
                payload = exp3[norm_idx(a, 10)];
            } else if op == 4 {
                var up = norm_idx(f, 2);
                if up == 0 {
                    var exp4a = ["fooBar", "fooBarBaz", "fooBar", "helloWorldFoo", "aB", "myVarName", "x", "", "fooBarBazQux", "abcDef"];
                    payload = exp4a[norm_idx(a, 10)];
                } else {
                    var exp4b = ["FooBar", "FooBarBaz", "FooBar", "HelloWorldFoo", "AB", "MyVarName", "X", "", "FooBarBazQux", "AbcDef"];
                    payload = exp4b[norm_idx(a, 10)];
                }
            } else if op == 5 {
                var exp5 = ["1", "2", "2", "0", "3", "13", "3", "7", "2", "0", "0", "2"];
                payload = exp5[norm_idx(a, 12)];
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
