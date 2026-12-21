cap fs

// sqlglot_shadow.cy — typed shadow oracle for frozen sqlglot T0 helper,
// timestamp, JSONPath, and boolean-cast contracts.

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

host fn bool_str(v: i64) -> str {
    if v == 1 { return "true"; }
    return "false";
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
                // subsecond_precision: nonzero 6-digit fraction -> 6; 3-digit -> 3.
                let k = norm_idx(a, 12);
                if k == 0 { payload = "6"; }
                else if k == 1 { payload = "3"; }
                else if k == 2 { payload = "6"; }
                else if k == 3 { payload = "6"; }
                else if k == 4 { payload = "6"; }
                else if k == 5 { payload = "6"; }
                else if k == 6 { payload = "6"; }
                else if k == 7 { payload = "6"; }
                else if k == 8 { payload = "6"; }
                else if k == 9 { payload = "6"; }
                else if k == 10 { payload = "0"; }
                else { payload = "0"; }
            } else if op == 1 {
                // dict_depth: maximum nesting depth across all branches.
                let k = norm_idx(a, 10);
                if k == 0 { payload = "2"; }
                else if k == 1 { payload = "3"; }
                else if k == 2 { payload = "3"; }
                else if k == 3 { payload = "4"; }
                else if k == 4 { payload = "4"; }
                else if k == 5 { payload = "4"; }
                else if k == 6 { payload = "1"; }
                else if k == 7 { payload = "1"; }
                else if k == 8 { payload = "2"; }
                else { payload = "4"; }
            } else if op == 2 {
                // JSONPath.parse(path).sql() must preserve all bracket indices.
                let k = norm_idx(a, 10);
                if k == 0 { payload = "$[1,0]"; }
                else if k == 1 { payload = "$[0,1]"; }
                else if k == 2 { payload = "$[1,2]"; }
                else if k == 3 { payload = "$[0]"; }
                else if k == 4 { payload = "$[1,0,2]"; }
                else if k == 5 { payload = "$[2,1,0]"; }
                else if k == 6 { payload = "$[0,0]"; }
                else if k == 7 { payload = "$[10,20]"; }
                else if k == 8 { payload = "$[1,10,0]"; }
                else { payload = "$[-1,0]"; }
            } else if op == 3 {
                // CAST(string AS BOOLEAN): false-like strings are false.
                let k = norm_idx(a, 8);
                if k == 0 || k == 1 || k == 2 { payload = "false"; }
                else if k == 3 || k == 4 || k == 5 { payload = "true"; }
                else { payload = "false"; }
            } else if op == 4 {
                // ensure_column_mapping: malformed strings raise ValueError.
                let k = norm_idx(a, 6);
                if k == 0 || k == 1 {
                    status = "err:ValueError";
                    payload = "";
                } else if k == 2 { payload = "id=INT"; }
                else if k == 3 { payload = "a=INT;b=TEXT"; }
                else if k == 4 { payload = "a=INT;b=TEXT;id=INT"; }
                else { payload = "x=BOOL"; }
            } else {
                status = "err:ValueError";
                payload = "";
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
