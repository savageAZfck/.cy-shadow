#!/usr/bin/env python3
"""Arm B legacy driver for frozen jsonschema T0 validation semantics."""
import json
import os
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "jsonschema"))
DEPS = "/tmp/cy_shadow_deps/jsonschema"
for p in (DEPS, FROZEN):
    if p and p not in sys.path:
        sys.path.insert(0, p)
from jsonschema import Draft202012Validator, Draft201909Validator, Draft7Validator  # noqa: E402

DIVS = [("0.1", 1, 10), ("0.01", 1, 100), ("0.001", 1, 1000), ("2.5", 25, 10),
        ("0.0001", 1, 10000), ("3", 3, 1), ("0.3", 3, 10), ("0.25", 25, 100)]
VALS = [("0.3", 3, 10), ("0.03", 3, 100), ("0.35", 35, 100), ("7.5", 75, 10),
        ("0.0075", 75, 10000), ("1", 1, 1), ("0", 0, 1), ("-0.3", -3, 10),
        ("0.6", 6, 10), ("15", 15, 1), ("2.5", 25, 10), ("0.0003", 3, 10000)]
INSTANCES = [
    (0, {}, False),
    (1, {"x": 1}, False),
    (2, {"y": 2}, False),
    (3, {"x": 1, "y": 2}, False),
    (4, {"x": 1, "y": "s"}, False),
    (5, {"x": "s"}, False),
]
UNIQUE_INSTANCES = [
    [[1], [True]],
    [[True], [1]],
    [1, True],
    [True, 1],
    [1, 1.0],
    [1.0, 1],
    [0, False],
    [{"a": 1}, {"a": 1}],
    [[1], [1]],
]
ENUM_CONST = [
    ({"enum": [[1]]}, [True]),
    ({"const": [1]}, [True]),
    ({"enum": [1]}, True),
    ({"const": 1}, True),
    ({"enum": [[1]]}, [1]),
    ({"const": {"a": 1}}, {"a": 1.0}),
    ({"const": 0}, False),
    ({"enum": [0]}, [False]),
]
ARRAY_CASES = [
    ({"items": False}, []),
    ({"items": False}, [1]),
    ({"items": True}, [1]),
    ({"items": {"type": "integer"}}, ["x"]),
]


def norm(x, m):
    return abs(int(x)) % m


def make_schema(variant, param):
    bool_ap = (param % 2 == 0)
    int_ap = {"type": "integer"}
    if variant == 0:
        return {"additionalProperties": bool_ap, "unevaluatedProperties": False}
    if variant == 1:
        return {"additionalProperties": int_ap, "unevaluatedProperties": False}
    if variant == 2:
        kind = param % 3
        ap = True if kind == 0 else (False if kind == 1 else int_ap)
        return {"allOf": [{"additionalProperties": ap}], "unevaluatedProperties": False}
    if variant == 3:
        kind = param % 3
        ap = True if kind == 0 else (False if kind == 1 else int_ap)
        return {"properties": {"x": {"type": "integer"}}, "additionalProperties": ap,
                "unevaluatedProperties": False}
    if variant == 4:
        return {"properties": {"x": {"type": "integer"}}, "additionalProperties": True,
                "unevaluatedProperties": False}
    return {"additionalProperties": False, "unevaluatedProperties": False}


def case(fields):
    op, a, b, c, d, e, f = fields
    try:
        if op == 0:
            di = norm(a, len(DIVS))
            vi = norm(b, len(VALS))
            div_s, dn, dd = DIVS[di]
            val_s, vn, vd = VALS[vi]
            schema = {"multipleOf": float(div_s)}
            instance = json.loads(val_s)
            vcls = [Draft202012Validator, Draft201909Validator, Draft7Validator][norm(e, 3)]
            r = vcls(schema).is_valid(instance)
            return "ok", "1" if r else "0"
        if op == 1:
            variant = norm(a, 6)
            icode = norm(b, 6)
            schema = make_schema(variant, d)
            instance = INSTANCES[icode][1]
            vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
            r = vcls(schema).is_valid(instance)
            return "ok", "1" if r else "0"
        if op == 2:
            idx = norm(a, len(UNIQUE_INSTANCES))
            schema = {"uniqueItems": True}
            instance = UNIQUE_INSTANCES[idx]
            vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
            r = vcls(schema).is_valid(instance)
            return "ok", "1" if r else "0"
        if op == 3:
            idx = norm(a, len(ENUM_CONST))
            schema, instance = ENUM_CONST[idx]
            vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
            r = vcls(schema).is_valid(instance)
            return "ok", "1" if r else "0"
        if op == 4:
            idx = norm(a, len(ARRAY_CASES))
            schema, instance = ARRAY_CASES[idx]
            vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
            r = vcls(schema).is_valid(instance)
            return "ok", "1" if r else "0"
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


def generate(n, out_path, manifest_path):
    state = 0xD1B54A32D192ED03
    mask = (1 << 64) - 1
    boundary = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 8, 9, 11, 12, 13, 17, 19, 23, 29, 31]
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
        op = i % 5
        vals = []
        for j in range(6):
            r = nxt()
            v = boundary[(r >> 8) % len(boundary)] if r % 100 < 70 else int((r >> 12) % 61) - 30
            vals.append(v)
        if op == 0:
            vals[1] = i % len(VALS)
            vals[3] = i // len(VALS)
        elif op == 1:
            vals[0] = (i // 6) % 6
            vals[1] = i % 6
            vals[3] = (i // 36) % 3
        elif op == 2:
            vals[0] = i % len(UNIQUE_INSTANCES)
        elif op == 3:
            vals[0] = i % len(ENUM_CONST)
        else:
            vals[0] = i % len(ARRAY_CASES)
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
    0: "multipleOf rejects exact decimal multiples",
    1: "unevaluatedProperties/additionalProperties evaluation mismatch",
    2: "uniqueItems treats JSON booleans and numbers as equal",
    3: "enum/const treats JSON booleans and numbers as equal",
    4: "array items schema keyword handling mismatch",
}
INVARIANTS = {
    0: "JSON Schema multipleOf must accept values that are exact decimal multiples of the divisor.",
    1: "additionalProperties schema evaluates matched properties; unevaluatedProperties must obey that evaluation.",
    2: "uniqueItems uses JSON equality: true and 1 are distinct, 1 and 1.0 are equal.",
    3: "enum/const use JSON equality: true and 1 are distinct.",
    4: "items: false must reject non-empty arrays in draft 2019-09/2020-12.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({"title": TITLES.get(op, "jsonschema divergence"),
                   "violated_invariant": INVARIANTS.get(op, "Validation must follow JSON Schema semantics.")}, fh)


REPRO_TEMPLATE = '''#!/usr/bin/env python3
import json, sys
sys.dont_write_bytecode = True
FROZEN = {frozen!r}
for p in ({deps!r}, FROZEN):
    sys.path.insert(0, p)
from jsonschema import Draft202012Validator, Draft201909Validator, Draft7Validator
fields = {fields!r}
op, a, b, c, d, e, f = fields
def norm(x, m): return abs(int(x)) % m
status, payload = "ok", ""
try:
    if op == 0:
        DIVS = {divs!r}; VALS = {vals!r}
        div_s, dn, dd = DIVS[norm(a, len(DIVS))]
        val_s, vn, vd = VALS[norm(b, len(VALS))]
        vcls = [Draft202012Validator, Draft201909Validator, Draft7Validator][norm(e, 3)]
        r = vcls({{"multipleOf": float(div_s)}}).is_valid(json.loads(val_s))
        status, payload = "ok", "1" if r else "0"
    elif op == 1:
        insts = {instances!r}
        variant = norm(a, 6); param = d
        bool_ap = (param % 2 == 0); int_ap = {{"type": "integer"}}
        def ms(variant, param):
            if variant == 0: return {{"additionalProperties": bool_ap, "unevaluatedProperties": False}}
            if variant == 1: return {{"additionalProperties": int_ap, "unevaluatedProperties": False}}
            if variant == 2:
                kind = param % 3; ap = True if kind == 0 else (False if kind == 1 else int_ap)
                return {{"allOf": [{{"additionalProperties": ap}}], "unevaluatedProperties": False}}
            if variant == 3:
                kind = param % 3; ap = True if kind == 0 else (False if kind == 1 else int_ap)
                return {{"properties": {{"x": {{"type": "integer"}}}}, "additionalProperties": ap, "unevaluatedProperties": False}}
            if variant == 4:
                return {{"properties": {{"x": {{"type": "integer"}}}}, "additionalProperties": True, "unevaluatedProperties": False}}
            return {{"additionalProperties": False, "unevaluatedProperties": False}}
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(ms(variant, param)).is_valid(insts[norm(b, 6)][1])
        status, payload = "ok", "1" if r else "0"
    elif op == 2:
        ui = {unique!r}
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls({{"uniqueItems": True}}).is_valid(ui[norm(a, len(ui))])
        status, payload = "ok", "1" if r else "0"
    elif op == 3:
        ec = {enum_const!r}
        schema, instance = ec[norm(a, len(ec))]
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(schema).is_valid(instance)
        status, payload = "ok", "1" if r else "0"
    elif op == 4:
        ac = {array_cases!r}
        schema, instance = ac[norm(a, len(ac))]
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(schema).is_valid(instance)
        status, payload = "ok", "1" if r else "0"
except Exception as exc:
    status, payload = "err:" + type(exc).__name__, ""
print("LEGACY:", status, payload)
print("EXPECTED:", {ostatus!r}, {opayload!r})
if (status, payload) != ({ostatus!r}, {opayload!r}):
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    code = REPRO_TEMPLATE.format(
        frozen=FROZEN, deps=DEPS, fields=fields, divs=DIVS, vals=VALS,
        instances=INSTANCES, unique=UNIQUE_INSTANCES, enum_const=ENUM_CONST,
        array_cases=ARRAY_CASES, ostatus=oracle_status, opayload=oracle_payload)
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
