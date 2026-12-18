import json, random, sys
from jsonschema import Draft202012Validator, Draft201909Validator, Draft7Validator, Draft6Validator, Draft4Validator

findings = []
def check(name, validator_cls, schema, instance, expected):
    try:
        got = validator_cls(schema).is_valid(instance)
    except Exception as e:
        got = f"EXC {type(e).__name__}: {e}"
    if got != expected:
        findings.append(f"{name}: schema={json.dumps(schema)} instance={json.dumps(instance)} expected={expected} got={got}")

# targeted semantic invariants
V = Draft202012Validator
check("additionalProperties_schema_unevaluated", V, {"additionalProperties":{"type":"integer"},"unevaluatedProperties":False}, {"a":1}, True)
check("additionalProperties_schema_unevaluated_in_allOf", V, {"allOf":[{"additionalProperties":{"type":"integer"}}],"unevaluatedProperties":False}, {"a":1}, True)
check("additionalProperties_schema_unevaluated_2019", Draft201909Validator, {"additionalProperties":{"type":"integer"},"unevaluatedProperties":False}, {"a":1}, True)
check("multipleOf_0.1_0.3", V, {"multipleOf":0.1}, 0.3, True)
check("multipleOf_0.01_0.03", V, {"multipleOf":0.01}, 0.03, True)
check("multipleOf_0.1_0.35", V, {"multipleOf":0.1}, 0.35, False)
check("multipleOf_2.5_7.5", V, {"multipleOf":2.5}, 7.5, True)
check("multipleOf_0.0001_0.0075", V, {"multipleOf":0.0001}, 0.0075, True)
check("patternProperties_inline_flag", V, {"patternProperties":{"(?i)^a":{"type":"integer"}}}, {"A":1}, True)
check("patternProperties_multiple_inline_flag", V, {"patternProperties":{"(?i)^a":{"type":"integer"},"^b":{"type":"integer"}}}, {"A":1}, True)
check("additionalProperties_patterns_inline_flag", V, {"patternProperties":{"(?i)^a":{}},"additionalProperties":False}, {"A":1}, True)
check("unevaluatedProperties_if_else", V, {"if":{"required":["a"]},"then":{"properties":{"b":{}}},"else":{"properties":{"c":{}}},"unevaluatedProperties":False}, {"c":1}, True)
check("unevaluatedProperties_dependentSchemas", V, {"dependentSchemas":{"a":{"properties":{"b":{}}}},"unevaluatedProperties":False}, {"a":1,"b":2}, True)
check("unevaluatedItems_contains_min0", V, {"contains":{"type":"integer"},"minContains":0,"unevaluatedItems":False}, [1,"x"], False)
check("unevaluatedItems_items_bool_false", V, {"items":False,"unevaluatedItems":False}, [], True)
check("unevaluatedItems_prefix_items", V, {"prefixItems":[{},{}],"items":{},"unevaluatedItems":False}, [1,2,3], True)
check("unevaluatedItems_allOf", V, {"allOf":[{"prefixItems":[{}]}],"unevaluatedItems":False}, [1], True)
check("uniqueItems_nested_bool_int", V, {"uniqueItems":True}, [[True],[1]], True)
check("uniqueItems_object_key_order", V, {"uniqueItems":True}, [{"a":1,"b":2},{"b":2,"a":1}], False)
check("enum_nested_bool_int", V, {"enum":[[1]]}, [True], False)
check("const_nested_bool_int", V, {"const":[1]}, [True], False)
check("required_unicode", V, {"required":["é"]}, {"é":1}, True)
check("maxLength_emoji", V, {"maxLength":1}, "😀", True)
check("minLength_emoji", V, {"minLength":1}, "😀", True)

# $dynamicRef / $anchor scope tests
schema_dyn = {
    "$schema":"https://json-schema.org/draft/2020-12/schema",
    "$id":"https://example.com/tree",
    "$dynamicAnchor":"node",
    "type":"object",
    "properties":{"data":True,"children":{"type":"array","items":{"$dynamicRef":"#node"}}},
}
check("dynamicRef_tree_ok", V, schema_dyn, {"data":1,"children":[{"data":2,"children":[]}]}, True)
check("dynamicRef_tree_bad", V, schema_dyn, {"data":1,"children":[{"data":2,"children":"x"}]}, False)

# $ref with unevaluatedProperties
schema_ref_uneval = {
    "$defs":{"base":{"properties":{"a":{}}}},
    "$ref":"#/$defs/base",
    "properties":{"b":{}},
    "unevaluatedProperties":False,
}
check("ref_siblings_uneval_ok", V, schema_ref_uneval, {"a":1,"b":2}, True)
check("ref_siblings_uneval_bad", V, schema_ref_uneval, {"a":1,"b":2,"c":3}, False)

# Metamorphic fuzzing: wrap schemas in equivalent applicators and compare.
rnd = random.Random(20250101)
def rand_scalar():
    return rnd.choice([None, True, False, 0, 1, -1, 0.5, "", "a", "b", "ab", []])
def rand_inst(d=0):
    if d > 2: return rnd.choice([None, True, False, 0, 1, 2, -1, 0.5, "", "a", "b"])
    t = rnd.randrange(6)
    if t == 0: return [rand_inst(d+1) for _ in range(rnd.randrange(4))]
    if t == 1: return {k: rand_inst(d+1) for k in rnd.sample(["a","b","c","x"], rnd.randrange(4))}
    return rand_scalar()
def rand_schema(d=0):
    if d > 2: return rnd.choice([True, False, {}, {"type":"integer"}, {"type":"string"}, {"const":1}])
    kws = {}
    if rnd.random() < 0.25: kws["type"] = rnd.choice(["object","array","string","number","integer","boolean","null"])
    if rnd.random() < 0.3: kws["properties"] = {k: rand_schema(d+1) for k in rnd.sample(["a","b","c"], rnd.randrange(3))}
    if rnd.random() < 0.2: kws["additionalProperties"] = rand_schema(d+1)
    if rnd.random() < 0.15: kws["patternProperties"] = {"^a": rand_schema(d+1)}
    if rnd.random() < 0.25: kws["items"] = rand_schema(d+1)
    if rnd.random() < 0.2: kws["prefixItems"] = [rand_schema(d+1) for _ in range(rnd.randrange(3))]
    if rnd.random() < 0.15: kws["contains"] = rand_schema(d+1)
    if rnd.random() < 0.2: kws["required"] = rnd.sample(["a","b","c"], rnd.randrange(4))
    if rnd.random() < 0.2: kws["minItems"] = rnd.randrange(3)
    if rnd.random() < 0.15: kws["maxItems"] = rnd.randrange(3)
    if rnd.random() < 0.2: kws["enum"] = [rand_inst(2) for _ in range(rnd.randrange(1,4))]
    if rnd.random() < 0.2: kws["const"] = rand_inst(2)
    if rnd.random() < 0.2: kws["not"] = rand_schema(d+1)
    if rnd.random() < 0.2: kws["allOf"] = [rand_schema(d+1) for _ in range(rnd.randrange(1,3))]
    if rnd.random() < 0.2: kws["anyOf"] = [rand_schema(d+1) for _ in range(rnd.randrange(1,3))]
    if rnd.random() < 0.15: kws["oneOf"] = [rand_schema(d+1) for _ in range(rnd.randrange(1,3))]
    if rnd.random() < 0.15: kws["if"] = rand_schema(d+1); kws["then"] = rand_schema(d+1); kws["else"] = rand_schema(d+1)
    if rnd.random() < 0.15: kws["unevaluatedProperties"] = rnd.choice([False, True, rand_schema(d+1)])
    if rnd.random() < 0.15: kws["unevaluatedItems"] = rnd.choice([False, True, rand_schema(d+1)])
    return kws

mism = 0
for i in range(3000):
    s = rand_schema()
    inst = rand_inst()
    try:
        base = V(s).is_valid(inst)
        wrappers = [
            ("allOf", {"allOf":[s]}),
            ("anyOf", {"anyOf":[s]}),
            ("oneOf", {"oneOf":[s]}),
            ("not_not", {"not":{"not":s}}),
        ]
        for name, w in wrappers:
            if name == "not_not" and ("unevaluatedProperties" in json.dumps(s) or "unevaluatedItems" in json.dumps(s)):
                continue
            got = V(w).is_valid(inst)
            if got != base:
                mism += 1
                if mism <= 5:
                    findings.append(f"metamorphic_{name}: base={base} wrapped={got} schema={json.dumps(s)} inst={json.dumps(inst)}")
    except Exception as e:
        findings.append(f"fuzz_exception: {type(e).__name__}: {e} schema={json.dumps(s)} inst={json.dumps(inst)}")
        if len([x for x in findings if x.startswith("fuzz_exception")]) > 5: break

print("FINDINGS", len(findings))
for f in findings: print(f)
