#!/Applications/Xcode.app/Contents/Developer/usr/bin/python3
import sys
sys.dont_write_bytecode = True
FROZEN = '/Users/adamclark/bad_apple/.cy-shadow/frozen/pygments'
sys.path.insert(0, FROZEN)
from pygments import util
STR_TABLE = ['1', '0', 'yes', 'YES', 'no', 'No', 'true', 'TRUE', 'false', 'off', 'on', 'maybe', '', ' 1 ', '2', 'a', 'A', 'b', 'B', '  a  b ', 'a\tb', '3.5', ' 4 ', '-2', '0 1', 'x y z']
ALLOWED_TABLES = [['a', 'b'], ['A', 'B'], ['1', '2'], ['yes', 'no']]
def pick_str(i):
    return STR_TABLE[abs(int(i)) % len(STR_TABLE)]
fields = [3, 0, 0, 0, 0, 0, -1]
op, a, b, c, d, e, f = fields
opts = {}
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
        status, payload = "ok", f"S:{hi}:{lo}:E"
    elif op == 5:
        seq = [abs(x) % 5 for x in (a, b, c, d, f)]
        seen = [e] if 0 <= e <= 4 else []
        r = util.duplicates_removed(seq, seen)
        status, payload = "ok", "S:" + ",".join(str(x) for x in r) + ":E"
except Exception as exc:
    status, payload = "err:" + type(exc).__name__, ""
EXPECTED_STATUS = 'err:OptionError'
EXPECTED_PAYLOAD = ''
print("LEGACY:", status, payload)
print("EXPECTED:", EXPECTED_STATUS, EXPECTED_PAYLOAD)
if (status, payload) != (EXPECTED_STATUS, EXPECTED_PAYLOAD):
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
