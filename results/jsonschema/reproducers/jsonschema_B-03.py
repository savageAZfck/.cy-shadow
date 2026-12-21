#!/Applications/Xcode.app/Contents/Developer/usr/bin/python3
import json, sys
sys.dont_write_bytecode = True
FROZEN = '/Users/adamclark/bad_apple/.cy-shadow/frozen/jsonschema'
for p in ('/tmp/cy_shadow_deps/jsonschema', FROZEN):
    sys.path.insert(0, p)
from jsonschema import Draft202012Validator, Draft201909Validator, Draft7Validator
fields = [3, 4, 0, 0, 0, 0, 0]
op, a, b, c, d, e, f = fields
def norm(x, m): return abs(int(x)) % m
status, payload = "ok", ""
try:
    if op == 0:
        DIVS = [('0.1', 1, 10), ('0.01', 1, 100), ('0.001', 1, 1000), ('2.5', 25, 10), ('0.0001', 1, 10000), ('3', 3, 1), ('0.3', 3, 10), ('0.25', 25, 100)]; VALS = [('0.3', 3, 10), ('0.03', 3, 100), ('0.35', 35, 100), ('7.5', 75, 10), ('0.0075', 75, 10000), ('1', 1, 1), ('0', 0, 1), ('-0.3', -3, 10), ('0.6', 6, 10), ('15', 15, 1), ('2.5', 25, 10), ('0.0003', 3, 10000)]
        div_s, dn, dd = DIVS[norm(a, len(DIVS))]
        val_s, vn, vd = VALS[norm(b, len(VALS))]
        vcls = [Draft202012Validator, Draft201909Validator, Draft7Validator][norm(e, 3)]
        r = vcls({"multipleOf": float(div_s)}).is_valid(json.loads(val_s))
        status, payload = "ok", "1" if r else "0"
    elif op == 1:
        insts = [(0, {}, False), (1, {'x': 1}, False), (2, {'y': 2}, False), (3, {'x': 1, 'y': 2}, False), (4, {'x': 1, 'y': 's'}, False), (5, {'x': 's'}, False)]
        variant = norm(a, 6); param = d
        bool_ap = (param % 2 == 0); int_ap = {"type": "integer"}
        def ms(variant, param):
            if variant == 0: return {"additionalProperties": bool_ap, "unevaluatedProperties": False}
            if variant == 1: return {"additionalProperties": int_ap, "unevaluatedProperties": False}
            if variant == 2:
                kind = param % 3; ap = True if kind == 0 else (False if kind == 1 else int_ap)
                return {"allOf": [{"additionalProperties": ap}], "unevaluatedProperties": False}
            if variant == 3:
                kind = param % 3; ap = True if kind == 0 else (False if kind == 1 else int_ap)
                return {"properties": {"x": {"type": "integer"}}, "additionalProperties": ap, "unevaluatedProperties": False}
            if variant == 4:
                return {"properties": {"x": {"type": "integer"}}, "additionalProperties": True, "unevaluatedProperties": False}
            return {"additionalProperties": False, "unevaluatedProperties": False}
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(ms(variant, param)).is_valid(insts[norm(b, 6)][1])
        status, payload = "ok", "1" if r else "0"
    elif op == 2:
        ui = [[[1], [True]], [[True], [1]], [1, True], [True, 1], [1, 1.0], [1.0, 1], [0, False], [{'a': 1}, {'a': 1}], [[1], [1]]]
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls({"uniqueItems": True}).is_valid(ui[norm(a, len(ui))])
        status, payload = "ok", "1" if r else "0"
    elif op == 3:
        ec = [({'enum': [[1]]}, [True]), ({'const': [1]}, [True]), ({'enum': [1]}, True), ({'const': 1}, True), ({'enum': [[1]]}, [[1]]), ({'const': {'a': 1}}, {'a': 1.0}), ({'const': 0}, False), ({'enum': [0]}, [False])]
        schema, instance = ec[norm(a, len(ec))]
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(schema).is_valid(instance)
        status, payload = "ok", "1" if r else "0"
    elif op == 4:
        ac = [({'items': False}, []), ({'items': False}, [1]), ({'items': True}, [1]), ({'items': {'type': 'integer'}}, ['x'])]
        schema, instance = ac[norm(a, len(ac))]
        vcls = [Draft202012Validator, Draft201909Validator][norm(e, 2)]
        r = vcls(schema).is_valid(instance)
        status, payload = "ok", "1" if r else "0"
except Exception as exc:
    status, payload = "err:" + type(exc).__name__, ""
print("LEGACY:", status, payload)
print("EXPECTED:", 'ok', '1')
if (status, payload) != ('ok', '1'):
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
