#!/usr/bin/env python3
"""Arm B legacy driver for frozen pygments T0 (pygments.util option helpers)."""
import json
import os
import stat
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "pygments"))
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
from pygments import util  # noqa: E402

STR_TABLE = [
    "1", "0", "yes", "YES", "no", "No", "true", "TRUE", "false", "off", "on",
    "maybe", "", " 1 ", "2", "a", "A", "b", "B", "  a  b ", "a\tb", "3.5",
    " 4 ", "-2", "0 1", "x y z",
]
ALLOWED_TABLES = [["a", "b"], ["A", "B"], ["1", "2"], ["yes", "no"]]


def pick_str(i):
    return STR_TABLE[abs(int(i)) % len(STR_TABLE)]


def fmt_status_payload(status, payload):
    return status, payload


def case(fields):
    op, a, b, c, d, e, f = fields
    opts = {}
    try:
        if op == 0:  # get_bool_opt
            vk = abs(e) % 5
            if vk == 1:
                val = int(a)
            elif vk == 2:
                val = pick_str(b)
            elif vk == 3:
                val = (a % 2 == 1)
            elif vk == 4:
                val = None
            else:
                val = "<absent>"
            if vk != 0:
                opts["k"] = val
            dk = abs(c) % 4
            default = None if dk == 0 else (False if dk == 1 else (True if dk == 2 else int(d)))
            r = util.get_bool_opt(opts, "k", default)
            return "ok", "1" if r else "0"
        if op == 1:  # get_int_opt
            vk = abs(e) % 6
            if vk == 1:
                val = int(a)
            elif vk == 2:
                val = pick_str(b)
            elif vk == 3:
                val = (a % 2 == 1)
            elif vk == 4:
                val = None
            elif vk == 5:
                val = float(a) / 2.0
            else:
                val = "<absent>"
            if vk != 0:
                opts["k"] = val
            dk = abs(c) % 2
            default = None if dk == 0 else int(d)
            r = util.get_int_opt(opts, "k", default)
            return "ok", str(r)
        if op == 2:  # get_list_opt
            vk = abs(e) % 6
            if vk == 1:
                val = pick_str(b)
            elif vk == 2:
                val = [int(a), int(b)]
            elif vk == 3:
                val = (int(a), int(b))
            elif vk == 4:
                val = None
            elif vk == 5:
                val = int(a)
            else:
                val = "<absent>"
            if vk != 0:
                opts["k"] = val
            default = None if abs(c) % 2 == 0 else [int(d)]
            r = util.get_list_opt(opts, "k", default)
            return "ok", "S:" + "|".join(str(x) for x in r) + ":E"
        if op == 3:  # get_choice_opt
            vk = abs(e) % 4
            if vk == 1:
                val = pick_str(b)
            elif vk == 2:
                val = int(a)
            elif vk == 3:
                val = None
            else:
                val = "<absent>"
            if vk != 0:
                opts["k"] = val
            default = None if abs(c) % 2 == 0 else pick_str(d)
            allowed = ALLOWED_TABLES[abs(a) % len(ALLOWED_TABLES)]
            normcase = (f % 2) == 1
            r = util.get_choice_opt(opts, "k", allowed, default, normcase)
            return "ok", "S:" + r + ":E"
        if op == 4:  # surrogatepair
            cp = abs(a) % 0x110000
            hi, lo = util.surrogatepair(cp)
            return "ok", f"S:{hi}:{lo}:E"
        if op == 5:  # duplicates_removed
            seq = [abs(x) % 5 for x in (a, b, c, d, f)]
            seen = [e] if 0 <= e <= 4 else []
            r = util.duplicates_removed(seq, seen)
            return "ok", "S:" + ",".join(str(x) for x in r) + ":E"
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


def generate(n, out_path, manifest_path):
    # deterministic xorshift64*
    state = 0x9E3779B97F4A7C15
    mask = (1 << 64) - 1
    boundary = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 10, -10, 13, 14, 15, 21, 22, 23, 24, 25, 26, 100]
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
            if r % 100 < 70:
                v = boundary[(r >> 8) % len(boundary)]
            else:
                v = int((r >> 12) % 61) - 30
            vals.append(v)
        # bias valid-ish values for option getters
        if op in (0, 1, 2) and i % 3 == 0:
            vals[4] = [1, 2, 3, 4, 0][i % 5]
        if op == 3 and i % 3 == 0:
            vals[4] = [1, 1, 1, 2, 3][i % 5]
            vals[0] = [0, 1, 2, 3][i % 4]
            vals[3] = [0, 15, 16, 17, 18][i % 5]
        if op == 4:
            vals[0] = [0, 65, 0x7FF, 0x800, 0xD7FF, 0xE000, 0xFFFF, 0x10000, 0x10FFFF, -1][i % 10]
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
    0: "get_bool_opt coercion/validation mismatch",
    1: "get_int_opt coercion/validation mismatch",
    2: "get_list_opt coercion/validation mismatch",
    3: "get_choice_opt validation/normcase mismatch",
    4: "surrogatepair encoding mismatch",
    5: "duplicates_removed order/dedup mismatch",
}
INVARIANTS = {
    0: "get_bool_opt must accept only documented bool forms and raise OptionError otherwise.",
    1: "get_int_opt must parse integers or raise OptionError; never leak a raw TypeError/ValueError.",
    2: "get_list_opt must split strings on whitespace, return lists, or raise OptionError.",
    3: "get_choice_opt must normalize by case when requested and raise OptionError for invalid values.",
    4: "surrogatepair(c) must return (0xD7C0 + (c >> 10), 0xDC00 + (c & 0x3FF)).",
    5: "duplicates_removed must preserve first-seen order and exclude already_seen items.",
}


def describe(manifest_path, line, out_path):
    fields = [int(x) for x in line.split(",")]
    op = fields[0]
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "pygments util divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Options must behave per docstring.")}, fh)


REPRO_TEMPLATE = '''#!/usr/bin/env python3
import sys
sys.dont_write_bytecode = True
FROZEN = {frozen!r}
sys.path.insert(0, FROZEN)
from pygments import util
STR_TABLE = {str_table!r}
ALLOWED_TABLES = {allowed!r}
def pick_str(i):
    return STR_TABLE[abs(int(i)) % len(STR_TABLE)]
fields = {fields!r}
op, a, b, c, d, e, f = fields
opts = {{}}
status, payload = "ok", ""
try:
    if op == 0:
        vk = abs(e) % 5
        val = [None, int(a), pick_str(b), (a % 2 == 1), None][vk] if vk != 0 else "<absent>"
        if vk != 0: opts["k"] = val
        dk = abs(c) % 4
        default = None if dk == 0 else (False if dk == 1 else (True if dk == 2 else int(d)))
        r = util.get_bool_opt(opts, "k", default)
        status, payload = "ok", "1" if r else "0"
    elif op == 1:
        vk = abs(e) % 6
        val = [[None, int(a), pick_str(b), (a % 2 == 1), None, float(a)/2.0][vk]][0] if vk != 0 else "<absent>"
        if vk != 0: opts["k"] = val
        dk = abs(c) % 2
        default = None if dk == 0 else int(d)
        r = util.get_int_opt(opts, "k", default)
        status, payload = "ok", str(r)
    elif op == 2:
        vk = abs(e) % 6
        if vk == 1: val = pick_str(b)
        elif vk == 2: val = [int(a), int(b)]
        elif vk == 3: val = (int(a), int(b))
        elif vk == 4: val = None
        elif vk == 5: val = int(a)
        else: val = "<absent>"
        if vk != 0: opts["k"] = val
        default = None if abs(c) % 2 == 0 else [int(d)]
        r = util.get_list_opt(opts, "k", default)
        status, payload = "ok", "S:" + "|".join(str(x) for x in r) + ":E"
    elif op == 3:
        vk = abs(e) % 4
        if vk == 1: val = pick_str(b)
        elif vk == 2: val = int(a)
        elif vk == 3: val = None
        else: val = "<absent>"
        if vk != 0: opts["k"] = val
        default = None if abs(c) % 2 == 0 else pick_str(d)
        allowed = ALLOWED_TABLES[abs(a) % len(ALLOWED_TABLES)]
        r = util.get_choice_opt(opts, "k", allowed, default, (f % 2) == 1)
        status, payload = "ok", "S:" + r + ":E"
    elif op == 4:
        cp = abs(a) % 0x110000
        hi, lo = util.surrogatepair(cp)
        status, payload = "ok", f"S:{{hi}}:{{lo}}:E"
    elif op == 5:
        seq = [abs(x) % 5 for x in (a, b, c, d, f)]
        seen = [e] if 0 <= e <= 4 else []
        r = util.duplicates_removed(seq, seen)
        status, payload = "ok", "S:" + ",".join(str(x) for x in r) + ":E"
except Exception as exc:
    status, payload = "err:" + type(exc).__name__, ""
EXPECTED_STATUS = {ostatus!r}
EXPECTED_PAYLOAD = {opayload!r}
print("LEGACY:", status, payload)
print("EXPECTED:", EXPECTED_STATUS, EXPECTED_PAYLOAD)
if (status, payload) != (EXPECTED_STATUS, EXPECTED_PAYLOAD):
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    code = REPRO_TEMPLATE.format(
        frozen=FROZEN, str_table=STR_TABLE, allowed=ALLOWED_TABLES, fields=fields,
        ostatus=oracle_status, opayload=oracle_payload)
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
