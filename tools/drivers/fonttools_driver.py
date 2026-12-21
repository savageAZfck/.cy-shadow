#!/usr/bin/env python3
"""Arm B legacy driver for frozen fonttools T0 misc math/geometry contracts."""
import inspect
import json
import os
import stat
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "fonttools"))
LIB = os.path.join(FROZEN, "Lib")
if LIB not in sys.path:
    sys.path.insert(0, LIB)

from fontTools.misc.arrayTools import calcBounds, pointInRect  # noqa: E402
from fontTools.misc.fixedTools import floatToFixed  # noqa: E402
from fontTools.misc.intTools import bit_indices  # noqa: E402
from fontTools.misc.roundTools import otRound  # noqa: E402
from fontTools.misc.transform import Transform  # noqa: E402


def case(fields):
    op, a, b, c, d, e, f = fields
    norm = lambda x, m: abs(int(x)) % m
    try:
        if op == 0:
            n = norm(a, 201) - 100
            value = n / 2.0
            return "ok", "S:%d:E" % otRound(value)
        if op == 1:
            bits = norm(b, 9)
            n = norm(a, 101) - 50
            value = n / 8.0
            fixed = floatToFixed(value, bits)
            return "ok", "S:%d:E" % fixed
        if op == 2:
            bounds = calcBounds([(a, b), (c, d), (e, f)])
            return "ok", "S:%d:%d:%d:%d:E" % (
                bounds[0], bounds[1], bounds[2], bounds[3],
            )
        if op == 3:
            inside = pointInRect((a, b), (c, d, e, f))
            return "ok", "1" if inside else "0"
        if op == 4:
            t = Transform(float(a), float(b), float(c), float(d), float(e), float(f))
            x, y = t.transformPoint((1, 1))
            return "ok", "S:%d:%d:E" % (int(round(x)), int(round(y)))
        if op == 5:
            v = norm(a, 256)
            idxs = bit_indices(v)
            return "ok", "S:" + ",".join(str(i) for i in idxs) + ":E"
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37]


def generate(n, out_path, manifest_path):
    state = 0xF0F0A11CE

    def nxt():
        nonlocal state
        x = state
        x ^= (x << 13) & 0xFFFFFFFFFFFFFFFF
        x ^= x >> 7
        x ^= (x << 17) & 0xFFFFFFFFFFFFFFFF
        state = x & 0xFFFFFFFFFFFFFFFF
        return state

    lines = []
    for i in range(n):
        op = i % 6
        vals = []
        for _ in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 70 else int((r >> 12) % 101) - 50
            vals.append(v)
        if op == 1:
            vals[1] = (i // 6) % 9
            vals[0] = (i // 54) % 101
        elif op == 0:
            vals[0] = (i // 6) % 201
        elif op == 5:
            vals[0] = (i // 6) % 257
        lines.append(",".join([str(op)] + [str(v) for v in vals]))
    with open(out_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def run(manifest_path, inputs_path, outputs_path):
    lines = [ln.strip() for ln in open(inputs_path) if ln.strip()]
    out = []
    for idx, line in enumerate(lines):
        fields = [int(x) for x in line.split(",")]
        status, payload = case(fields)
        out.append(f"L {idx} {status} {payload}")
    with open(outputs_path, "w") as fh:
        fh.write("\n".join(out) + ("\n" if out else ""))


TITLES = {
    0: "otRound half-up rounding mismatch",
    1: "floatToFixed fixed-point rounding mismatch",
    2: "calcBounds bounding rectangle mismatch",
    3: "pointInRect boundary/ordering mismatch",
    4: "Transform.transformPoint coordinate mismatch",
    5: "bit_indices set-bit listing mismatch",
}
INVARIANTS = {
    0: "otRound rounds fractional halves toward +Infinity for positive and negative inputs.",
    1: "floatToFixed(value, precisionBits) equals floor(value * 2**precisionBits + 0.5).",
    2: "calcBounds returns (min x, min y, max x, max y) over the three input points.",
    3: "pointInRect is inclusive on both axes and uses the rectangle ordering exactly as supplied.",
    4: "Transform(xx, xy, yx, yy, dx, dy).transformPoint((1,1)) is (xx+yx+dx, xy+yy+dy).",
    5: "bit_indices(v) lists set-bit positions from least significant to most significant, with 0 for empty bits.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({
            "title": TITLES.get(op, "fonttools divergence"),
            "violated_invariant": INVARIANTS.get(op, "fonttools misc utility result must match its contract."),
        }, fh)


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    src = inspect.getsource(case)
    code = f'''#!{sys.executable}
import sys
sys.dont_write_bytecode = True
FROZEN = {FROZEN!r}
LIB = {LIB!r}
if LIB not in sys.path:
    sys.path.insert(0, LIB)
from fontTools.misc.arrayTools import calcBounds, pointInRect
from fontTools.misc.fixedTools import floatToFixed
from fontTools.misc.intTools import bit_indices
from fontTools.misc.roundTools import otRound
from fontTools.misc.transform import Transform

{src}
fields = {fields!r}
status, payload = case(fields)
expected = ({oracle_status!r}, {oracle_payload!r})
print("LEGACY:", status, payload)
print("EXPECTED:", expected[0], expected[1])
if (status, payload) != expected:
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''
    with open(out_path, "w") as fh:
        fh.write(code)
    os.chmod(out_path, 0o755)


def main():
    cmd = sys.argv[1]
    if cmd == "generate":
        generate(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "describe":
        describe(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "repro":
        repro(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else "")
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
