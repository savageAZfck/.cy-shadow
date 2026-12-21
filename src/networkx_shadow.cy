cap fs

// networkx_shadow.cy — typed shadow oracle for frozen networkx T0 graph laws on
// small graphs: connected components, BFS shortest path, triangles, degrees,
// density, and self-loop counts.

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
            let n = norm_idx(a, 5) + 1;
            var us = [0, 0, 0];
            var vs = [0, 0, 0];
            us[0] = norm_idx(b, n);
            vs[0] = norm_idx(c, n);
            us[1] = norm_idx(d, n);
            vs[1] = norm_idx(e, n);
            us[2] = norm_idx(f, n);
            vs[2] = norm_idx(a, n);
            var status = "ok";
            var payload = "";

            if op == 0 {
                var comp = [0, 1, 2, 3, 4, 0];
                var ei = 0;
                while ei < 3 {
                    let cu = comp[us[ei]];
                    let cv = comp[vs[ei]];
                    if cu != cv {
                        var j = 0;
                        while j < n {
                            if comp[j] == cv { comp[j] = cu; }
                            j += 1;
                        }
                    }
                    ei += 1;
                }
                var count = 0;
                var i = 0;
                while i < n {
                    var first = 1;
                    var j = 0;
                    while j < i {
                        if comp[j] == comp[i] { first = 0; }
                        j += 1;
                    }
                    if first == 1 { count += 1; }
                    i += 1;
                }
                payload = str(count);
            } else if op == 1 {
                var adj = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
                var ei = 0;
                while ei < 3 {
                    let u = us[ei];
                    let v = vs[ei];
                    if u != v {
                        adj[u * 5 + v] = 1;
                        adj[v * 5 + u] = 1;
                    }
                    ei += 1;
                }
                let s = norm_idx(b, n);
                let t = norm_idx(c, n);
                var dist = [-1, -1, -1, -1, -1];
                dist[s] = 0;
                var step = 0;
                while step < n {
                    var i = 0;
                    while i < n {
                        if dist[i] == step {
                            var j = 0;
                            while j < n {
                                if adj[i * 5 + j] == 1 && dist[j] < 0 { dist[j] = step + 1; }
                                j += 1;
                            }
                        }
                        i += 1;
                    }
                    step += 1;
                }
                if dist[t] >= 0 { payload = str(dist[t]); }
                else { status = "err:NetworkXNoPath"; }
            } else if op == 2 {
                var adj = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
                var ei = 0;
                while ei < 3 {
                    let u = us[ei];
                    let v = vs[ei];
                    if u != v {
                        adj[u * 5 + v] = 1;
                        adj[v * 5 + u] = 1;
                    }
                    ei += 1;
                }
                var tris = 0;
                var i = 0;
                while i < n {
                    var j = i + 1;
                    while j < n {
                        var k = j + 1;
                        while k < n {
                            if adj[i * 5 + j] == 1 && adj[j * 5 + k] == 1 && adj[i * 5 + k] == 1 { tris += 1; }
                            k += 1;
                        }
                        j += 1;
                    }
                    i += 1;
                }
                payload = str(tris);
            } else if op == 3 {
                var adj = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
                var ei = 0;
                while ei < 3 {
                    let u = us[ei];
                    let v = vs[ei];
                    if u == v { adj[u * 5 + u] = 1; }
                    else { adj[u * 5 + v] = 1; adj[v * 5 + u] = 1; }
                    ei += 1;
                }
                var deg = [0, 0, 0, 0, 0];
                var i = 0;
                while i < n {
                    if adj[i * 5 + i] == 1 { deg[i] = deg[i] + 2; }
                    var j = 0;
                    while j < n {
                        if j != i && adj[i * 5 + j] == 1 { deg[i] = deg[i] + 1; }
                        j += 1;
                    }
                    i += 1;
                }
                var i = 0;
                while i < n {
                    var j = 0;
                    while j + 1 < n {
                        if deg[j] > deg[j + 1] {
                            let tmp = deg[j];
                            deg[j] = deg[j + 1];
                            deg[j + 1] = tmp;
                        }
                        j += 1;
                    }
                    i += 1;
                }
                var res = "";
                var i = 0;
                while i < n {
                    if i > 0 { res = res + ","; }
                    res = res + str(deg[i]);
                    i += 1;
                }
                payload = "S:" + res + ":E";
            } else if op == 4 {
                var adj = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
                var ei = 0;
                while ei < 3 {
                    let u = us[ei];
                    let v = vs[ei];
                    if u != v {
                        adj[u * 5 + v] = 1;
                        adj[v * 5 + u] = 1;
                    }
                    ei += 1;
                }
                var m = 0;
                var i = 0;
                while i < n {
                    var j = i + 1;
                    while j < n {
                        if adj[i * 5 + j] == 1 { m += 1; }
                        j += 1;
                    }
                    i += 1;
                }
                let den = n * (n - 1);
                if den == 0 { payload = "0"; }
                else { payload = str((2 * m * 1000000 + den / 2) / den); }
            } else {
                var sl = [0, 0, 0, 0, 0];
                var ei = 0;
                while ei < 3 {
                    let u = us[ei];
                    let v = vs[ei];
                    if u == v { sl[u] = 1; }
                    ei += 1;
                }
                var cnt = 0;
                var i = 0;
                while i < n {
                    if sl[i] == 1 { cnt += 1; }
                    i += 1;
                }
                payload = str(cnt);
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
