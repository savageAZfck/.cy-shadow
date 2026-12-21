cap fs

// remeda_shadow.cy — typed shadow oracle for frozen remeda T0 array utilities:
// chunk partitioning and size validation, difference, unique, clamp, range,
// and ascending numeric sortBy.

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
                let lenv = norm_idx(a, 6);
                let size = d;
                if size <= 0 { status = "err:RangeError"; }
                else {
                    var arr = [0, 0, 0, 0, 0, 0];
                    arr[0] = norm_idx(b, 5);
                    arr[1] = norm_idx(c, 5);
                    arr[2] = norm_idx(d, 5);
                    arr[3] = norm_idx(e, 5);
                    arr[4] = norm_idx(f, 5);
                    // NOTE: chunk size uses the raw d field, elements start at b.
                    // Recompute element slice starting from b..f shifted as driver.
                    arr[0] = norm_idx(b, 5);
                    arr[1] = norm_idx(c, 5);
                    arr[2] = norm_idx(d, 5);
                    arr[3] = norm_idx(e, 5);
                    arr[4] = norm_idx(f, 5);
                    var res = "[";
                    var pos = 0;
                    var firstchunk = 1;
                    while pos < lenv {
                        if firstchunk == 0 { res = res + ","; }
                        res = res + "[";
                        var k = 0;
                        while k < size && pos < lenv {
                            if k > 0 { res = res + ","; }
                            res = res + str(arr[pos]);
                            k += 1;
                            pos += 1;
                        }
                        res = res + "]";
                        firstchunk = 0;
                    }
                    res = res + "]";
                    payload = res;
                }
            } else if op == 1 {
                var A = [0, 0, 0, 0];
                A[0] = norm_idx(a, 4);
                A[1] = norm_idx(b, 4);
                A[2] = norm_idx(c, 4);
                A[3] = norm_idx(d, 4);
                let B0 = norm_idx(e, 4);
                let B1 = norm_idx(f, 4);
                var res = "[";
                var cnt = 0;
                var i = 0;
                while i < 4 {
                    let v = A[i];
                    if v != B0 && v != B1 {
                        if cnt > 0 { res = res + ","; }
                        res = res + str(v);
                        cnt += 1;
                    }
                    i += 1;
                }
                res = res + "]";
                payload = res;
            } else if op == 2 {
                var arr = [0, 0, 0, 0, 0];
                arr[0] = norm_idx(a, 4);
                arr[1] = norm_idx(b, 4);
                arr[2] = norm_idx(c, 4);
                arr[3] = norm_idx(d, 4);
                arr[4] = norm_idx(e, 4);
                var keptv = [0, 0, 0, 0, 0];
                var res = "[";
                var kept = 0;
                var i = 0;
                while i < 5 {
                    let v = arr[i];
                    var dup = 0;
                    var j = 0;
                    while j < kept {
                        if keptv[j] == v { dup = 1; }
                        j += 1;
                    }
                    if dup == 0 {
                        if kept > 0 { res = res + ","; }
                        res = res + str(v);
                        keptv[kept] = v;
                        kept += 1;
                    }
                    i += 1;
                }
                res = res + "]";
                payload = res;
            } else if op == 3 {
                var value = a;
                let minv = norm_idx(b, 4);
                let maxv = minv + norm_idx(c, 4);
                if value < minv { value = minv; }
                if value > maxv { value = maxv; }
                payload = str(value);
            } else if op == 4 {
                let start = norm_idx(a, 9) - 4;
                let endv = norm_idx(b, 9) - 4;
                var res = "[";
                var cnt = 0;
                var v = start;
                while v < endv {
                    if cnt > 0 { res = res + ","; }
                    res = res + str(v);
                    cnt += 1;
                    v += 1;
                }
                res = res + "]";
                payload = res;
            } else {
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
                var res = "[";
                var i = 0;
                while i < 5 {
                    if i > 0 { res = res + ","; }
                    res = res + str(arr[i]);
                    i += 1;
                }
                res = res + "]";
                payload = res;
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
