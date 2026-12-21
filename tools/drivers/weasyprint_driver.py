#!/usr/bin/env python3
"""Arm B legacy driver for frozen weasyprint T0 pure modules.

Loads frozen weasyprint.matrix, weasyprint.svg.utils and weasyprint.css.counters
through a package shim so the optional Pango/cffi stack is not imported.
"""
import inspect
import json
import os
import stat
import sys
import types
import importlib

sys.dont_write_bytecode = True

DEPS = "/tmp/cy_shadow_deps_h2/weasyprint"
FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "weasyprint"))
for _p in (DEPS, FROZEN):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)

def _load_weasy():
    wp = types.ModuleType("weasyprint")
    wp.__path__ = [os.path.join(FROZEN, "weasyprint")]
    wp.__version__ = "63.0"
    sys.modules["weasyprint"] = wp
    wcss = types.ModuleType("weasyprint.css")
    wcss.__path__ = [os.path.join(FROZEN, "weasyprint", "css")]
    sys.modules["weasyprint.css"] = wcss
    wsvg = types.ModuleType("weasyprint.svg")
    wsvg.__path__ = [os.path.join(FROZEN, "weasyprint", "svg")]
    sys.modules["weasyprint.svg"] = wsvg
    logger = importlib.import_module("weasyprint.logger")
    wp.LOGGER = logger.LOGGER
    matrix_mod = importlib.import_module("weasyprint.matrix")
    svg_utils = importlib.import_module("weasyprint.svg.utils")
    counters_mod = importlib.import_module("weasyprint.css.counters")
    return matrix_mod.Matrix, svg_utils, counters_mod.CounterStyle

Matrix, svgutils, CounterStyle = _load_weasy()

ALPHA_TABLE = ["50%", "0%", "100%", "25%", "0.25", "-1", "150%", " 75% ", "", "abc"]
ALPHA_MILLI = [500, 0, 1000, 250, 250, 0, 1000, 750, None, None]
SIZE_TABLE = ["2px", "1in", "3pt", "50%", "2em", "4ex", "2rem", "bogus", ""]


def norm(x, m):
    return abs(int(x)) % m


def make_counter(style_id):
    cs = CounterStyle()
    dec = tuple(("string", str(i)) for i in range(10))
    alpha = tuple(("string", chr(ord("a") + i)) for i in range(26))
    base = {
        "negative": (("string", "-"), ("string", "")),
        "prefix": ("string", ""),
        "suffix": ("string", ""),
        "range": "auto",
        "pad": (0, ""),
        "fallback": "decimal",
        "symbols": (),
        "additive_symbols": (),
    }
    if style_id == 0:
        base.update({"system": (None, "numeric", None), "symbols": dec})
    elif style_id == 1:
        base.update({"system": (None, "alphabetic", None), "symbols": alpha})
    elif style_id == 2:
        base.update({"system": (None, "cyclic", None),
                     "symbols": (("string", "a"), ("string", "b"), ("string", "c"))})
    elif style_id == 3:
        base.update({"system": (None, "symbolic", None),
                     "symbols": (("string", "*"), ("string", "+"))})
    else:
        base.update({"system": (None, "additive", None),
                     "additive_symbols": ((5, ("string", "V")), (1, ("string", "I")))})
    cs["decimal"] = {
        "system": (None, "numeric", None),
        "negative": (("string", "-"), ("string", "")),
        "prefix": ("string", ""),
        "suffix": ("string", ""),
        "range": "auto",
        "pad": (0, ""),
        "fallback": "decimal",
        "symbols": dec,
        "additive_symbols": (),
    }
    cs[f"style{style_id}"] = base
    return cs


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            m = Matrix(a, b, c, d, e, f)
            det = m.determinant
            if isinstance(det, float) and det.is_integer():
                det = int(det)
            return "ok", str(det)
        if op == 1:
            m = Matrix(a, b, c, d, e, f)
            x = norm(a, 7) - 3
            y = norm(b, 7) - 3
            rx, ry = m.transform_point(x, y)
            return "ok", f"{int(round(rx))},{int(round(ry))}"
        if op == 2:
            aa = 1 if norm(a, 2) == 1 else -1
            bb = norm(b, 5) - 2
            ee = norm(e, 11) - 5
            ff = norm(f, 11) - 5
            m = Matrix(aa, bb, 0, 1, ee, ff)
            vals = [int(round(float(v))) for v in m.invert.values]
            return "ok", ",".join(str(v) for v in vals)
        if op == 3:
            idx = norm(a, len(ALPHA_TABLE))
            val = svgutils.alpha_value(ALPHA_TABLE[idx])
            return "ok", str(int(round(val * 1000)))
        if op == 4:
            idx = norm(a, len(SIZE_TABLE))
            fs = norm(b, 21)
            pct = norm(c, 101) + 1
            val = svgutils.size(SIZE_TABLE[idx], font_size=fs, percentage_reference=pct)
            return "ok", str(int(round(val * 1000)))
        if op == 5:
            style_id = norm(a, 5)
            val = norm(b, 31) - 15
            cs = make_counter(style_id)
            out = cs.render_value(val, counter_name=f"style{style_id}")
            return "ok", str(out)
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37, 41, 47]


def generate(n, out_path, manifest_path):
    state = 0x9E3779B97F4A7C15
    mask = (1 << 64) - 1
    def nxt():
        nonlocal state
        x = state
        x ^= (x >> 12)
        x ^= (x << 25) & mask
        x ^= (x >> 27)
        state = x & mask
        return (x * 0x2545F4914F6CDD1D) & mask
    lines = []
    for i in range(n):
        op = i % 6
        vals = []
        for j in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 75 else int((r >> 12) % 101) - 50
            vals.append(v)
        if op in (0, 1, 2):
            for j in range(6):
                vals[j] = norm(vals[j], 9) - 4 if op in (0, 1) else norm(vals[j], 11) - 5
        elif op == 3:
            vals[0] = (i // 6) % len(ALPHA_TABLE)
        elif op == 4:
            vals[0] = (i // 6) % len(SIZE_TABLE)
            vals[1] = norm(vals[1], 21)
            vals[2] = norm(vals[2], 101) + 1
        elif op == 5:
            vals[0] = (i // 6) % 5
            vals[1] = norm(vals[1], 31) - 15
        lines.append(",".join([str(op)] + [str(v) for v in vals]))
    with open(out_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def run(manifest_path, inputs_path, outputs_path):
    lines = [l.strip() for l in open(inputs_path) if l.strip()]
    out = []
    for idx, line in enumerate(lines):
        fields = [int(x) for x in line.split(",")]
        status, payload = case(fields)
        out.append(f"L {idx} {status} {payload}")
    with open(outputs_path, "w") as fh:
        fh.write("\n".join(out) + ("\n" if out else ""))


TITLES = {
    0: "Matrix.determinant mismatch",
    1: "Matrix.transform_point mismatch",
    2: "Matrix.invert mismatch",
    3: "SVG alpha_value clamp/parsing mismatch",
    4: "SVG size unit conversion mismatch",
    5: "counter style rendering mismatch",
}
INVARIANTS = {
    0: "det([[a,b,0],[c,d,0],[e,f,1]]) = a*d - b*c.",
    1: "transform_point(x,y) applies the affine matrix: (x*a + y*c + e, x*b + y*d + f).",
    2: "Inverting a unimodular affine matrix yields integer inverse values matching the adjugate formula.",
    3: "alpha_value clamps numeric and percentage strings to [0,1] and rejects non-numeric input.",
    4: "size resolves px/in/pt/%/em/ex/rem to CSS pixels and unknown units to 0.",
    5: "Counter styles render numeric, alphabetic, cyclic, symbolic and additive values per CSS Counter Styles 3.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "weasyprint divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Pure CSS helper result must match its contract.")}, fh)


TEMPLATE = '''#!/usr/bin/env python3
import sys, os, types, importlib
sys.dont_write_bytecode = True
DEPS = {deps!r}
FROZEN = {frozen!r}
for _p in (DEPS, FROZEN):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)
wp = types.ModuleType("weasyprint")
wp.__path__ = [os.path.join(FROZEN, "weasyprint")]
wp.__version__ = "63.0"
sys.modules["weasyprint"] = wp
wcss = types.ModuleType("weasyprint.css")
wcss.__path__ = [os.path.join(FROZEN, "weasyprint", "css")]
sys.modules["weasyprint.css"] = wcss
wsvg = types.ModuleType("weasyprint.svg")
wsvg.__path__ = [os.path.join(FROZEN, "weasyprint", "svg")]
sys.modules["weasyprint.svg"] = wsvg
logger = importlib.import_module("weasyprint.logger")
wp.LOGGER = logger.LOGGER
Matrix = importlib.import_module("weasyprint.matrix").Matrix
svgutils = importlib.import_module("weasyprint.svg.utils")
CounterStyle = importlib.import_module("weasyprint.css.counters").CounterStyle
ALPHA_TABLE = {alpha_table!r}
SIZE_TABLE = {size_table!r}
def norm(x, m):
    return abs(int(x)) % m
{make_counter_src}
{case_src}
fields = {fields!r}
status, payload = case(fields)
expected = ({ostatus!r}, {opayload!r})
print("LEGACY:", status, payload)
print("EXPECTED:", expected[0], expected[1])
if (status, payload) != expected:
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    code = TEMPLATE.format(deps=DEPS, frozen=FROZEN, alpha_table=ALPHA_TABLE,
                           size_table=SIZE_TABLE, make_counter_src=inspect.getsource(make_counter),
                           case_src=inspect.getsource(case), fields=fields,
                           ostatus=oracle_status, opayload=oracle_payload)
    code = code.replace("#!/usr/bin/env python3", "#!" + sys.executable, 1)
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
