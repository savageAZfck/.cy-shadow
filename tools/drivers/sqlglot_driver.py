#!/usr/bin/env python3
"""Arm B legacy driver for frozen sqlglot T0 helper/time/jsonpath contracts.

Exercises real frozen sqlglot functions:
  op 0: sqlglot.time.subsecond_precision
  op 1: sqlglot.helper.dict_depth
  op 2: sqlglot.jsonpath.parse
  op 3: sqlglot.executor.env.cast(..., BOOLEAN)
  op 4: sqlglot.schema.ensure_column_mapping
"""
import inspect
import json
import os
import stat
import sys

sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "sqlglot"))
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)

import sqlglot  # noqa: E402
from sqlglot import exp  # noqa: E402
from sqlglot.executor import env as exec_env  # noqa: E402
from sqlglot.helper import dict_depth  # noqa: E402
from sqlglot.jsonpath import parse as parse_jsonpath  # noqa: E402
from sqlglot.schema import ensure_column_mapping  # noqa: E402
from sqlglot.time import subsecond_precision  # noqa: E402

TS = [
    "2023-01-01 00:00:00.123456",
    "2023-01-01 00:00:00.123",
    "2023-01-01 00:00:00.000001",
    "2023-01-01 00:00:00.000100",
    "2023-01-01 00:00:00.001000",
    "2023-01-01 00:00:00.010000",
    "2023-01-01 00:00:00.100000",
    "2023-01-01 00:00:00.999999",
    "2023-01-01 00:00:00.123000",
    "2023-01-01 00:00:00.120000",
    "bad",
    "2023-01-01 00:00:00",
]

DICTS = [
    {"a": {}},
    {"a": {"b": {}}},
    {"a": {}, "b": {"c": {}}},
    {"a": {}, "b": {"c": {"d": {}}}},
    {"a": {"b": {}}, "c": {"d": {"e": {}}}},
    {"a": {"b": {"c": {}}}, "x": {}},
    {},
    {"a": "b"},
    {"a": {"b": "c"}, "d": {}},
    {"a": {}, "b": {"c": {"d": {}}}, "e": {}},
]

PATHS = [
    "$[1,0]",
    "$[0,1]",
    "$[1,2]",
    "$[0]",
    "$[1,0,2]",
    "$[2,1,0]",
    "$[0,0]",
    "$[10,20]",
    "$[1,10,0]",
    "$[-1,0]",
]

BOOLS = ["false", "FALSE", "0", "true", "TRUE", "1", "", "False"]

MAPPINGS = ["id", "", "id:INT", "a:INT,b:TEXT", "a:INT,b:TEXT,id:INT", "  x : BOOL "]


def norm(x, m):
    return abs(int(x)) % m


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            s = TS[norm(a, len(TS))]
            return "ok", str(subsecond_precision(s))
        if op == 1:
            obj = DICTS[norm(a, len(DICTS))]
            return "ok", str(dict_depth(obj))
        if op == 2:
            path = PATHS[norm(a, len(PATHS))]
            return "ok", parse_jsonpath(path).sql()
        if op == 3:
            s = BOOLS[norm(a, len(BOOLS))]
            val = exec_env.cast(s, exp.DataType.Type.BOOLEAN)
            return "ok", "true" if val else "false"
        if op == 4:
            mapping = MAPPINGS[norm(a, len(MAPPINGS))]
            result = ensure_column_mapping(mapping)
            return "ok", ";".join(f"{k}={v}" for k, v in sorted(result.items()))
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37]


def generate(n, out_path, manifest_path):
    state = 0x5A17C0DE
    def nxt():
        nonlocal state
        x = state
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        state = x & 0xFFFFFFFF
        return state
    lines = []
    for i in range(n):
        op = i % 5
        vals = []
        for _ in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 70 else int((r >> 12) % 101) - 50
            vals.append(v)
        # Ensure every selector index is covered deterministically.
        vals[0] = (i // 5) % 24
        if op == 0:
            vals[1] = (i // 5) % len(TS)
        elif op == 1:
            vals[1] = (i // 5) % len(DICTS)
        elif op == 2:
            vals[1] = (i // 5) % len(PATHS)
        elif op == 3:
            vals[1] = (i // 5) % len(BOOLS)
        elif op == 4:
            vals[1] = (i // 5) % len(MAPPINGS)
        lines.append(",".join(str(x) for x in [op] + vals))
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
    0: "subsecond_precision misclassifies six-digit fractional timestamps with leading/trailing zeros",
    1: "dict_depth follows only the first dictionary value and under-reports mixed nesting",
    2: "JSONPath bracket union drops zero indices after a comma",
    3: "CAST of non-empty false-like strings to BOOLEAN yields true",
    4: "ensure_column_mapping raises IndexError instead of ValueError for malformed column strings",
}
INVARIANTS = {
    0: "A timestamp literal with any nonzero fractional microseconds must report precision 6; a 3-digit fraction reports 3 and no fraction reports 0.",
    1: "dict_depth returns the maximum nesting depth across every value in the dictionary.",
    2: "A bracket list in a JSONPath must preserve every listed index, including zero, and serialize all of them in order.",
    3: "Casting 'false', 'FALSE', '0', or 'False' to BOOLEAN must return false; only 'true', 'TRUE', and '1' return true.",
    4: "A malformed column mapping string raises ValueError consistently; valid entries parse into name/type pairs stripped of whitespace.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({
            "title": TITLES.get(op, "sqlglot divergence"),
            "violated_invariant": INVARIANTS.get(op, "Frozen sqlglot helper behavior must match its documented contract."),
        }, fh)


TEMPLATE = '''#!/usr/bin/env python3
import sys, os, json
sys.dont_write_bytecode = True
FROZEN = {frozen!r}
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
import sqlglot
from sqlglot import exp
from sqlglot.executor import env as exec_env
from sqlglot.helper import dict_depth
from sqlglot.jsonpath import parse as parse_jsonpath
from sqlglot.schema import ensure_column_mapping
from sqlglot.time import subsecond_precision
TS = {ts!r}
DICTS = {dicts!r}
PATHS = {paths!r}
BOOLS = {bools!r}
MAPPINGS = {mappings!r}
def norm(x, m):
    return abs(int(x)) % m
{case_src}
fields = {fields!r}
status, payload = case(fields)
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
    code = TEMPLATE.format(
        frozen=FROZEN, ts=TS, dicts=DICTS, paths=PATHS, bools=BOOLS, mappings=MAPPINGS,
        case_src=inspect.getsource(case), fields=fields,
        ostatus=oracle_status, opayload=oracle_payload,
    )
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
