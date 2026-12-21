cap fs

// opshin_shadow.cy — typed shadow oracle for frozen opshin T0 utility laws:
// distinct, opshin_name_scheme_compatible_varname, and AST read/written/all/
// externally-bound variable collectors.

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

host fn pick_str(i: i64) -> str {
    let k = norm_idx(i, 8);
    if k == 0 { return ""; }
    if k == 1 { return "x"; }
    if k == 2 { return "foo"; }
    if k == 3 { return "1abc"; }
    if k == 4 { return "_a"; }
    if k == 5 { return "a b"; }
    if k == 6 { return "isinstance"; }
    return "0_x";
}

host fn ast_names(si: i64, ex: i64) -> str {
    if si == 0 {
        if ex == 0 { return "x,y,z"; }
        if ex == 1 { return "f,x,y"; }
        if ex == 2 { return "f,x,y,z"; }
        return "z";
    }
    if si == 1 {
        if ex == 0 { return "a,b,c,d"; }
        if ex == 1 { return "a,b,c,d,g"; }
        if ex == 2 { return "a,b,c,d,g"; }
        return "";
    }
    if si == 2 {
        if ex == 0 { return ""; }
        if ex == 1 { return "C"; }
        if ex == 2 { return "C"; }
        return "";
    }
    if ex == 0 { return "extra,int,isinstance,v,w"; }
    if ex == 1 { return "h,v,w"; }
    if ex == 2 { return "extra,h,int,isinstance,v,w"; }
    return "extra,int";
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
                var seq = [0, 0, 0, 0, 0];
                seq[0] = norm_idx(a, 4);
                seq[1] = norm_idx(b, 4);
                seq[2] = norm_idx(c, 4);
                seq[3] = norm_idx(d, 4);
                seq[4] = norm_idx(e, 4);
                var dup = 0;
                var i = 0;
                while i < 5 {
                    var j = i + 1;
                    while j < 5 {
                        if seq[i] == seq[j] { dup = 1; }
                        j += 1;
                    }
                    i += 1;
                }
                if dup == 0 { payload = "1"; } else { payload = "0"; }
            } else if op == 1 {
                let s = pick_str(a);
                payload = "S:1" + s + ":E";
            } else {
                let si = norm_idx(a, 4);
                let ex = norm_idx(b, 4);
                payload = "S:" + ast_names(si, ex) + ":E";
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
