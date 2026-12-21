#!/usr/bin/env python3
"""Arm B legacy driver for frozen opshin T0 utility semantics."""
import ast
import inspect
import json
import os
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "opshin"))
DEPS = "/tmp/cy_shadow_deps/opshin"
for p in (DEPS, FROZEN):
    if p not in sys.path:
        sys.path.insert(0, p)
from opshin import util  # noqa: E402

STR_TABLE = ["", "x", "foo", "1abc", "_a", "a b", "isinstance", "0_x"]
SNIPS = [
    "def f(x: int) -> int:\n    y: int = x + z\n    return y\n",
    "def g(a: int, b: int):\n    c = a\n    if b:\n        d = c\n    return d\n",
    "class C:\n    skip = 1\n    def m(self, q):\n        return q + r\n",
    "def h(v: int):\n    w = isinstance(v, int)\n    return w + extra\n",
]


def norm(x, m):
    return abs(int(x)) % m


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            seq = [norm(a, 4), norm(b, 4), norm(c, 4), norm(d, 4), norm(e, 4)]
            return "ok", "1" if util.distinct(seq) else "0"
        if op == 1:
            s = STR_TABLE[norm(a, len(STR_TABLE))]
            return "ok", "S:" + util.opshin_name_scheme_compatible_varname(s) + ":E"
        if op == 2:
            si = norm(a, len(SNIPS))
            ex = norm(b, 4)
            tree = ast.parse(SNIPS[si])
            fn = [util.read_vars, util.written_vars, util.all_vars, util.externally_bound_vars][ex]
            names = fn(tree)
            return "ok", "S:" + ",".join(names) + ":E"
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37]


def generate(n, out_path, manifest_path):
    state = 0x1234ABCD5678EF90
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
        op = i % 3
        vals = []
        for j in range(6):
            r = nxt()
            vals.append(BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 75 else int((r >> 12) % 61) - 30)
        if op == 0:
            for j in range(4):
                vals[j] = (i // 3 + j) % 5
        elif op == 1:
            vals[0] = (i // 3) % len(STR_TABLE)
        else:
            vals[0] = (i // 3) % len(SNIPS)
            vals[1] = (i // (3 * len(SNIPS))) % 4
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
    0: "distinct duplicate detection mismatch",
    1: "name scheme compatible varname mismatch",
    2: "AST variable collector mismatch",
}
INVARIANTS = {
    0: "distinct(xs) is true exactly when len(xs) equals the number of unique elements.",
    1: "opshin_name_scheme_compatible_varname prefixes the name with '1'.",
    2: "read/written/all/externally_bound variable collectors follow AST scoping rules.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "opshin divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Utility result must match its documented contract.")}, fh)


TEMPLATE = '''#!/usr/bin/env python3
import sys, ast
sys.dont_write_bytecode = True
FROZEN = {frozen!r}
DEPS = {deps!r}
for p in (DEPS, FROZEN):
    if p not in sys.path:
        sys.path.insert(0, p)
from opshin import util
STR_TABLE = {str_table!r}
SNIPS = {snips!r}
fields = {fields!r}
def norm(x, m):
    return abs(int(x)) % m
{case_src}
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
    code = TEMPLATE.format(frozen=FROZEN, deps=DEPS, str_table=STR_TABLE, snips=SNIPS, fields=fields,
                           case_src=inspect.getsource(case), ostatus=oracle_status, opayload=oracle_payload)
    code = code.replace('#!/usr/bin/env python3', '#!' + sys.executable, 1)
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
