cap fs

// pygments_shadow.cy — typed shadow oracle for pygments T0 public utility contracts.
// Covers pygments.util: get_bool_opt, get_int_opt, get_list_opt, get_choice_opt,
// surrogatepair and duplicates_removed.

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

host fn pick_str(i: i64) -> str {
    let k = i % 26;
    if k == 0 { return "1"; }
    if k == 1 { return "0"; }
    if k == 2 { return "yes"; }
    if k == 3 { return "YES"; }
    if k == 4 { return "no"; }
    if k == 5 { return "No"; }
    if k == 6 { return "true"; }
    if k == 7 { return "TRUE"; }
    if k == 8 { return "false"; }
    if k == 9 { return "off"; }
    if k == 10 { return "on"; }
    if k == 11 { return "maybe"; }
    if k == 12 { return ""; }
    if k == 13 { return " 1 "; }
    if k == 14 { return "2"; }
    if k == 15 { return "a"; }
    if k == 16 { return "A"; }
    if k == 17 { return "b"; }
    if k == 18 { return "B"; }
    if k == 19 { return "  a  b "; }
    if k == 20 { return "a\tb"; }
    if k == 21 { return "3.5"; }
    if k == 22 { return " 4 "; }
    if k == 23 { return "-2"; }
    if k == 24 { return "0 1"; }
    return "x y z";
}

host fn lower_str(i: i64) -> str {
    let k = i % 26;
    if k == 3 { return "yes"; }
    if k == 5 { return "no"; }
    if k == 7 { return "true"; }
    if k == 8 { return "false"; }
    if k == 9 { return "off"; }
    if k == 10 { return "on"; }
    if k == 11 { return "maybe"; }
    if k == 14 { return "2"; }
    if k == 16 { return "a"; }
    if k == 18 { return "b"; }
    if k == 19 { return "  a  b "; }
    if k == 21 { return "3.5"; }
    if k == 22 { return " 4 "; }
    if k == 24 { return "0 1"; }
    if k == 25 { return "x y z"; }
    return pick_str(k);
}

host fn split_canon(i: i64) -> str {
    let k = i % 26;
    if k == 12 { return ""; }
    if k == 19 { return "a|b"; }
    if k == 20 { return "a|b"; }
    if k == 24 { return "0|1"; }
    if k == 25 { return "x|y|z"; }
    if k == 13 { return "1"; }
    if k == 22 { return "4"; }
    return pick_str(k);
}

host fn str_as_int(si: i64) -> i64 {
    let k = si % 26;
    if k == 0 { return 1; }
    if k == 1 { return 0; }
    if k == 13 { return 1; }
    if k == 14 { return 2; }
    if k == 22 { return 4; }
    if k == 23 { return -2; }
    return 1000000;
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
                let vk = norm_idx(e, 5);
                var is_absent = 0;
                if vk == 0 { is_absent = 1; }
                var result = 0;
                var have_val = 0;
                if is_absent == 1 {
                    let dk = norm_idx(c, 4);
                    if dk == 0 { status = "err:OptionError"; }
                    else if dk == 1 { result = 0; have_val = 1; }
                    else if dk == 2 { result = 1; have_val = 1; }
                    else { if d != 0 { result = 1; } else { result = 0; } have_val = 1; }
                } else if vk == 1 {
                    if a != 0 { result = 1; } else { result = 0; }
                    have_val = 1;
                } else if vk == 2 {
                    let si = norm_idx(b, 26);
                    let s = lower_str(si);
                    if s == "1" || s == "yes" || s == "true" || s == "on" { result = 1; have_val = 1; }
                    else if s == "0" || s == "no" || s == "false" || s == "off" { result = 0; have_val = 1; }
                    else { status = "err:OptionError"; }
                } else if vk == 3 {
                    if norm_idx(a, 2) == 1 { result = 1; } else { result = 0; }
                    have_val = 1;
                } else {
                    status = "err:OptionError";
                }
                if status == "ok" && have_val == 1 {
                    if result == 1 { payload = "1"; } else { payload = "0"; }
                } else { status = "err:OptionError"; }
            }
            if op == 1 {
                let vk = norm_idx(e, 6);
                var iv = 0;
                var okv = 0;
                var present = 0;
                if vk != 0 { present = 1; }
                if vk == 1 { iv = a; okv = 1; }
                else if vk == 2 {
                    let si = norm_idx(b, 26);
                    let r = str_as_int(si);
                    if r != 1000000 { iv = r; okv = 1; }
                } else if vk == 3 {
                    if norm_idx(a, 2) == 1 { iv = 1; } else { iv = 0; }
                    okv = 1;
                } else if vk == 4 {
                    okv = 0;
                } else if vk == 5 {
                    let xf = f64(a) / 2.0;
                    if xf < 0.0 { iv = -i64(-xf); } else { iv = i64(xf); }
                    okv = 1;
                } else {
                    let dk = norm_idx(c, 2);
                    if dk == 0 { okv = 0; }
                    else { iv = d; okv = 1; }
                }
                if present == 1 && okv == 0 { status = "err:OptionError"; }
                else if okv == 1 { payload = str(iv); }
                else { status = "err:OptionError"; }
            }
            if op == 2 {
                let vk = norm_idx(e, 6);
                var res = "";
                var okv = 0;
                if vk == 0 {
                    let dk = norm_idx(c, 2);
                    if dk == 0 { okv = 0; }
                    else { res = str(d); okv = 1; }
                } else if vk == 1 {
                    let si = norm_idx(b, 26);
                    res = split_canon(si);
                    okv = 1;
                } else if vk == 2 {
                    res = str(a) + "|" + str(b);
                    okv = 1;
                } else if vk == 3 {
                    res = str(a) + "|" + str(b);
                    okv = 1;
                } else {
                    okv = 0;
                }
                if okv == 1 { payload = "S:" + res + ":E"; }
                else { status = "err:OptionError"; }
            }
            if op == 3 {
                let vk = norm_idx(e, 4);
                var choice = "";
                var have = 0;
                var normcase = 0;
                if norm_idx(f, 2) == 1 { normcase = 1; }
                if vk == 0 {
                    let dk = norm_idx(c, 2);
                    if dk == 0 { status = "err:OptionError"; }
                    else {
                        let si = norm_idx(d, 26);
                        if normcase == 1 { choice = lower_str(si); } else { choice = pick_str(si); }
                        have = 1;
                    }
                } else if vk == 1 {
                    let si = norm_idx(b, 26);
                    if normcase == 1 { choice = lower_str(si); } else { choice = pick_str(si); }
                    have = 1;
                } else {
                    status = "err:OptionError";
                }
                if status == "ok" && have == 1 {
                    let ai = norm_idx(a, 4);
                    var found = 0;
                    if ai == 0 {
                        if choice == "a" || choice == "b" { found = 1; }
                    } else if ai == 1 {
                        if choice == "A" || choice == "B" { found = 1; }
                    } else if ai == 2 {
                        if choice == "1" || choice == "2" { found = 1; }
                    } else {
                        if choice == "yes" || choice == "no" { found = 1; }
                    }
                    if found == 1 { payload = "S:" + choice + ":E"; }
                    else { status = "err:OptionError"; }
                }
            }
            if op == 4 {
                var cp = a % 1114112;
                if cp < 0 { cp = -cp; }
                let hi = 55232 + (cp / 1024);
                let lo = 56320 + (cp % 1024);
                payload = "S:" + str(hi) + ":" + str(lo) + ":E";
            }
            if op == 5 {
                var seq = [0, 0, 0, 0, 0];
                seq[0] = norm_idx(a, 5);
                seq[1] = norm_idx(b, 5);
                seq[2] = norm_idx(c, 5);
                seq[3] = norm_idx(d, 5);
                seq[4] = norm_idx(f, 5);
                var seenv = -1;
                if e >= 0 && e <= 4 { seenv = e; }
                var kept = 0;
                var keptv = [0, 0, 0, 0, 0];
                var res = "";
                var i = 0;
                while i < 5 {
                    let v = seq[i];
                    if v != seenv {
                        var dup = 0;
                        var j = 0;
                        while j < kept {
                            if keptv[j] == v { dup = 1; }
                            j += 1;
                        }
                        if dup == 0 {
                            if len(res) > 0 { res = res + ","; }
                            res = res + str(v);
                            keptv[kept] = v;
                            kept += 1;
                        }
                    }
                    i += 1;
                }
                payload = "S:" + res + ":E";
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
