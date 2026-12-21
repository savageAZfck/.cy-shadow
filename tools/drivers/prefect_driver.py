#!/usr/bin/env python3
"""Arm B legacy driver for frozen prefect T0 pure collection/text helpers."""
import inspect
import json
import os
import sys
import types
import importlib

sys.dont_write_bytecode = True

DEPS = "/tmp/cy_shadow_deps/opshin"
FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "prefect"))
for _p in (DEPS, FROZEN):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)

def _load_prefect():
    pf = types.ModuleType("prefect")
    pf.__path__ = [os.path.join(FROZEN, "src", "prefect")]
    sys.modules["prefect"] = pf
    put = types.ModuleType("prefect.utilities")
    put.__path__ = [os.path.join(FROZEN, "src", "prefect", "utilities")]
    sys.modules["prefect.utilities"] = put
    coll = importlib.import_module("prefect.utilities.collections")
    textm = importlib.import_module("prefect.utilities.text")
    return coll, textm

collections, textutil = _load_prefect()


def norm(x, m):
    return abs(int(x)) % m


def build_nested(a, b, c):
    # Deterministic nested dict with string keys and numeric-string keys.
    k1 = ["a", "b", "1", "x"][norm(a, 4)]
    k2 = ["b", "1", "2", "c"][norm(b, 4)]
    v = norm(c, 10)
    return {k1: {k2: v, "leaf": v + 1}, "top": {"1": v + 2}}


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            dct = build_nested(a, b, c)
            k1 = ["a", "b", "1", "x"][norm(a, 4)]
            k2 = ["b", "1", "2", "c"][norm(b, 4)]
            if norm(d, 3) == 0:
                keys = [k1, k2]
            elif norm(d, 3) == 1:
                keys = f"{k1}.{k2}"
            else:
                keys = [k1, "1"]
            default = norm(f, 7) - 3
            val = collections.get_from_dict(dct, keys, default)
            if isinstance(val, bool):
                val = 1 if val else 0
            if isinstance(val, (int, float, str)):
                return "ok", str(val)
            return "ok", "other"
        if op == 1:
            # extract_instances with one type; choose whether any element matches.
            n = norm(a, 4)
            objs = list(range(n)) if norm(b, 2) == 0 else ["s"] * n
            if norm(c, 2) == 0:
                res = collections.extract_instances(objs, int)
            else:
                res = collections.extract_instances(objs, str)
            return "ok", f"{len(res)}:" + ",".join(str(x) for x in res)
        if op == 2:
            # flatten/unflatten roundtrip law on a generated nested dict.
            dct = build_nested(a, b, c)
            flat = collections.dict_to_flatdict(dct)
            back = collections.flatdict_to_dict(flat)
            return "ok", "1" if back == dct else "0"
        if op == 3:
            # deep merge of two small nested dicts; check override and preserved key.
            d1 = build_nested(a, b, c)
            d2 = {"a": {"z": norm(d, 5)}, "top": {"1": norm(e, 5)}}
            merged = collections.deep_merge(d1, d2)
            k1 = ["a", "b", "1", "x"][norm(a, 4)]
            return "ok", f"{merged['a']['z']},{merged['top']['1']},{1 if k1 in merged else 0}"
        if op == 4:
            # set_in_dict path creation; read back the stored value.
            dct = {"a": {"b": 0}} if norm(a, 2) == 0 else {}
            p1 = ["a", "b", "c"][norm(b, 3)]
            p2 = ["b", "c", "d"][norm(c, 3)]
            val = norm(d, 9)
            collections.set_in_dict(dct, [p1, p2], val)
            return "ok", str(dct[p1][p2])
        if op == 5:
            # isiterable on representative Python values.
            objs = ["abc", b"abc", [1], 7, {"a": 1}]
            out = collections.isiterable(objs[norm(a, 5)])
            return "ok", "1" if out else "0"
        if op == 6:
            # remove_nested_keys must remove the key recursively.
            dct = build_nested(a, b, c)
            key = ["a", "b", "1", "x", "leaf"][norm(d, 5)]
            out = collections.remove_nested_keys([key], dct)
            return "ok", "0" if f"'{key}':" in repr(out) else "1"
        if op == 7:
            # batched_iterable invariant: concatenated batches equal input.
            size = norm(a, 4)
            n = norm(b, 8)
            items = list(range(n))
            batches = list(collections.batched_iterable(items, size))
            flat = [x for batch in batches for x in batch]
            return "ok", f"{len(batches)}:" + ",".join(str(x) for x in flat)
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37, 41, 47]


def generate(n, out_path, manifest_path):
    state = 0xD1B54A32D192ED03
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
        op = i % 8
        vals = []
        for j in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 75 else int((r >> 12) % 101) - 50
            vals.append(v)
        if op == 5:
            vals[0] = (i // 8) % 17 - 2
        elif op == 7:
            vals[0] = (i // 8) % 5
            vals[1] = (i // 40) % 9
        elif op == 1:
            vals[2] = (i // 8) % 2
            vals[1] = (i // 16) % 2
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
    0: "get_from_dict numeric-string key lookup mismatch",
    1: "extract_instances empty result mismatch",
    2: "dict_to_flatdict/flatdict_to_dict roundtrip mismatch",
    3: "deep_merge result mismatch",
    4: "set_in_dict path creation mismatch",
    5: "isiterable classification mismatch",
    6: "remove_nested_keys result mismatch",
    7: "batched_iterable batch handling mismatch",
}
INVARIANTS = {
    0: "get_from_dict resolves dictionary keys by their actual key values, including numeric strings.",
    1: "extract_instances returns a list of matching instances, or [] when no object matches the single requested type.",
    2: "dict_to_flatdict followed by flatdict_to_dict returns an equal nested dictionary.",
    3: "deep_merge recursively merges nested dicts, with values from merge overriding leaves in dct.",
    4: "set_in_dict creates missing intermediate dicts and stores value at the final key.",
    5: "isiterable is true for collections such as list/dict and false for scalar strings, bytes, and ints.",
    6: "remove_nested_keys removes the named key recursively from all nested dictionaries.",
    7: "batched_iterable yields consecutive batches whose concatenation equals the input and rejects size <= 0.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "prefect divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Pure utility result must match its contract.")}, fh)


TEMPLATE = '''#!/usr/bin/env python3
import sys, os, types, importlib
sys.dont_write_bytecode = True
DEPS = {deps!r}
FROZEN = {frozen!r}
for _p in (DEPS, FROZEN):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)
pf = types.ModuleType("prefect")
pf.__path__ = [os.path.join(FROZEN, "src", "prefect")]
sys.modules["prefect"] = pf
put = types.ModuleType("prefect.utilities")
put.__path__ = [os.path.join(FROZEN, "src", "prefect", "utilities")]
sys.modules["prefect.utilities"] = put
collections = importlib.import_module("prefect.utilities.collections")
textutil = importlib.import_module("prefect.utilities.text")
def norm(x, m):
    return abs(int(x)) % m
{build_nested_src}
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
    code = TEMPLATE.format(deps=DEPS, frozen=FROZEN, build_nested_src=inspect.getsource(build_nested),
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
