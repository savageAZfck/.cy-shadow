#!/Users/adamclark/.local/share/uv/python/cpython-3.11-macos-aarch64-none/bin/python3.11
import sys, os, json
sys.dont_write_bytecode = True
FROZEN = '/Users/adamclark/bad_apple/.cy-shadow/frozen/sqlglot'
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
import sqlglot
from sqlglot import exp
from sqlglot.executor import env as exec_env
from sqlglot.helper import dict_depth
from sqlglot.jsonpath import parse as parse_jsonpath
from sqlglot.schema import ensure_column_mapping
from sqlglot.time import subsecond_precision
TS = ['2023-01-01 00:00:00.123456', '2023-01-01 00:00:00.123', '2023-01-01 00:00:00.000001', '2023-01-01 00:00:00.000100', '2023-01-01 00:00:00.001000', '2023-01-01 00:00:00.010000', '2023-01-01 00:00:00.100000', '2023-01-01 00:00:00.999999', '2023-01-01 00:00:00.123000', '2023-01-01 00:00:00.120000', 'bad', '2023-01-01 00:00:00']
DICTS = [{'a': {}}, {'a': {'b': {}}}, {'a': {}, 'b': {'c': {}}}, {'a': {}, 'b': {'c': {'d': {}}}}, {'a': {'b': {}}, 'c': {'d': {'e': {}}}}, {'a': {'b': {'c': {}}}, 'x': {}}, {}, {'a': 'b'}, {'a': {'b': 'c'}, 'd': {}}, {'a': {}, 'b': {'c': {'d': {}}}, 'e': {}}]
PATHS = ['$[1,0]', '$[0,1]', '$[1,2]', '$[0]', '$[1,0,2]', '$[2,1,0]', '$[0,0]', '$[10,20]', '$[1,10,0]', '$[-1,0]']
BOOLS = ['false', 'FALSE', '0', 'true', 'TRUE', '1', '', 'False']
MAPPINGS = ['id', '', 'id:INT', 'a:INT,b:TEXT', 'a:INT,b:TEXT,id:INT', '  x : BOOL ']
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

fields = [4, 0, 0, 0, 0, 0, 0]
status, payload = case(fields)
EXPECTED_STATUS = 'err:ValueError'
EXPECTED_PAYLOAD = ''
print("LEGACY:", status, payload)
print("EXPECTED:", EXPECTED_STATUS, EXPECTED_PAYLOAD)
if (status, payload) != (EXPECTED_STATUS, EXPECTED_PAYLOAD):
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
