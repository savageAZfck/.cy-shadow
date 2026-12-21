#!/Users/adamclark/.local/share/uv/python/cpython-3.11-macos-aarch64-none/bin/python3.11
import sys, os, types, importlib
sys.dont_write_bytecode = True
DEPS = '/tmp/cy_shadow_deps/opshin'
FROZEN = '/Users/adamclark/bad_apple/.cy-shadow/frozen/prefect'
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

fields = [1, 0, 0, 0, 0, 0, 0]
status, payload = case(fields)
expected = ('ok', '0:')
print("LEGACY:", status, payload)
print("EXPECTED:", expected[0], expected[1])
if (status, payload) != expected:
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
