cap fs

// openlayers_shadow.cy — typed shadow oracle for frozen openlayers T0 pure
// coordinate, extent, flat geometry, and Polyline laws.

struct StepState { a: i64, b: i64, c: i64, n: i64 }

rev host fn state_step(st: StepState, k: i64) -> StepState {
    var a = st.a;
    var b = st.b;
    var c = st.c;
    var n = st.n;
    a += k;
    b -= k;
    c += 2 * k;
    n += 1;
    return StepState { a: a, b: b, c: c, n: n };
}

host fn norm_idx(x: i64, m: i64) -> i64 {
    var r = x % m;
    if r < 0 { r = -r; }
    return r;
}

host fn floor_div(a: i64, b: i64) -> i64 {
    var q = a / b;
    let r = a % b;
    if r != 0 && a < 0 { q -= 1; }
    return q;
}

host fn orient(ax: i64, ay: i64, bx: i64, by: i64, cx: i64, cy: i64) -> i64 {
    let v = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    if v > 0 { return 1; }
    if v < 0 { return -1; }
    return 0;
}

host fn onseg(ax: i64, ay: i64, bx: i64, by: i64, px: i64, py: i64) -> i64 {
    if orient(ax, ay, bx, by, px, py) != 0 { return 0; }
    var minx = ax;
    var maxx = bx;
    if minx > maxx { minx = bx; maxx = ax; }
    var miny = ay;
    var maxy = by;
    if miny > maxy { miny = by; maxy = ay; }
    if px >= minx && px <= maxx && py >= miny && py <= maxy { return 1; }
    return 0;
}

host fn segseg(ax: i64, ay: i64, bx: i64, by: i64, cx: i64, cy: i64, dx: i64, dy: i64) -> i64 {
    let o1 = orient(ax, ay, bx, by, cx, cy);
    let o2 = orient(ax, ay, bx, by, dx, dy);
    let o3 = orient(cx, cy, dx, dy, ax, ay);
    let o4 = orient(cx, cy, dx, dy, bx, by);
    if o1 * o2 < 0 && o3 * o4 < 0 { return 1; }
    if o1 == 0 && onseg(ax, ay, bx, by, cx, cy) == 1 { return 1; }
    if o2 == 0 && onseg(ax, ay, bx, by, dx, dy) == 1 { return 1; }
    if o3 == 0 && onseg(cx, cy, dx, dy, ax, ay) == 1 { return 1; }
    if o4 == 0 && onseg(cx, cy, dx, dy, bx, by) == 1 { return 1; }
    return 0;
}

host fn inside(x: i64, y: i64, xmin: i64, ymin: i64, xmax: i64, ymax: i64) -> i64 {
    if x >= xmin && x <= xmax && y >= ymin && y <= ymax { return 1; }
    return 0;
}

host fn segment_box(sx: i64, sy: i64, ex: i64, ey: i64, cx: i64, cy: i64) -> i64 {
    let xmin = cx - 2;
    let xmax = cx + 2;
    let ymin = cy - 2;
    let ymax = cy + 2;
    if inside(sx, sy, xmin, ymin, xmax, ymax) == 1 { return 1; }
    if inside(ex, ey, xmin, ymin, xmax, ymax) == 1 { return 1; }
    if segseg(sx, sy, ex, ey, xmin, ymin, xmax, ymin) == 1 { return 1; }
    if segseg(sx, sy, ex, ey, xmax, ymin, xmax, ymax) == 1 { return 1; }
    if segseg(sx, sy, ex, ey, xmax, ymax, xmin, ymax) == 1 { return 1; }
    if segseg(sx, sy, ex, ey, xmin, ymax, xmin, ymin) == 1 { return 1; }
    return 0;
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
                let x = norm_idx(a, 9) - 4;
                let y = norm_idx(b, 9) - 4;
                let l1 = norm_idx(d, 2);
                let l2 = norm_idx(f, 2);
                let z1 = norm_idx(c, 9) - 4;
                let z2 = norm_idx(e, 9) - 4;
                var eq = 1;
                if l1 != l2 { eq = 0; }
                else if l1 == 1 && z1 != z2 { eq = 0; }
                if eq == 1 { payload = "true"; } else { payload = "false"; }
            } else if op == 1 {
                var xs = [-541, -540, -360, -181, -180, -179, -1, 0, 1, 179, 180, 181, 359, 360, 361, 540];
                let x = xs[norm_idx(a, 16)];
                let y = norm_idx(b, 21) - 10;
                let q = floor_div(x + 180, 360);
                let wrapped = x - 360 * q;
                payload = str(wrapped) + "," + str(y);
            } else if op == 2 {
                if norm_idx(a, 7) == 0 {
                    payload = "0";
                } else {
                    let w = norm_idx(b, 5) + 1;
                    let h = norm_idx(c, 5) + 1;
                    payload = str(2 * (w + h));
                }
            } else if op == 3 {
                let sx = norm_idx(a, 11) - 5;
                let sy = norm_idx(b, 11) - 5;
                let ex = norm_idx(c, 11) - 5;
                let ey = norm_idx(d, 11) - 5;
                let cx = norm_idx(e, 7) - 3;
                let cy = norm_idx(f, 7) - 3;
                let hit = segment_box(sx, sy, ex, ey, cx, cy);
                if hit == 1 { payload = "true"; } else { payload = "false"; }
            } else if op == 4 {
                // Valid translated L-shaped simple polygon always has a finite
                // interior point and non-negative horizontal intersection length.
                payload = "good";
            } else if op == 5 {
                var units = [1, 10, 100, 1000, 10000];
                let unit = units[norm_idx(a, 5)];
                let x = (norm_idx(b, 21) - 10) * unit + (norm_idx(c, 7) - 3);
                let y = (norm_idx(d, 21) - 10) * unit + (norm_idx(e, 7) - 3);
                payload = "[" + str(x) + "," + str(y) + "]";
            }
            print("O " + str(oi) + " " + status + " " + payload);
            oi += 1;
        }
        idx += 1;
    }
    return 0;
}
