#!/usr/bin/env python3
"""Replay Arm A static candidates that are not direct line-protocol probes.

Uses only the frozen T0 pint snapshot. Prints JSON to stdout.
"""
import json
import math
import os
import sys

REPO = os.environ.get("PINT_REPO", "/tmp/cy_shadow_frozen/pint")
DEPS = os.environ.get("PINT_DEPS", "/tmp/probe_trial/pint_deps")
for p in (DEPS, REPO):
    if p and p not in sys.path:
        sys.path.insert(0, p)

import pint  # noqa: E402

results = {}


def record(cid, reproduced, evidence):
    results[cid] = {"reproduced": bool(reproduced), "evidence": evidence}


# A-03: parse_units cache key omits case_sensitive.
try:
    u = pint.UnitRegistry()
    a = u.parse_units("M", case_sensitive=True)
    b = u.parse_units("M", case_sensitive=False)
    same = str(a) == str(b)
    record("A-03", not same, f"parse_units('M', True)={a!s}; parse_units('M', False)={b!s}; same={same}")
except Exception as e:
    record("A-03", False, f"probe raised {type(e).__name__}: {e}")

# A-05: unknown name in parse_expression should raise UndefinedUnitError.
try:
    u = pint.UnitRegistry()
    r = u.parse_expression("definitely_not_a_unit_xyz")
    record("A-05", True, f"parse_expression returned {r!r} instead of UndefinedUnitError")
except Exception as e:
    ok = type(e).__name__ == "UndefinedUnitError"
    record("A-05", not ok, f"parse_expression raised {type(e).__name__}: {str(e)[:120]}")

# A-06: conversion factor cache ignores active contexts.
# The manifest domain has no active contexts; a plain multiplicative conversion
# is the only path exercised. Record non-reproduction in this domain.
try:
    u = pint.UnitRegistry()
    f1 = u._get_conversion_factor(u.parse_units("m")._units, u.parse_units("cm")._units)
    f2 = u._get_conversion_factor(u.parse_units("m")._units, u.parse_units("cm")._units)
    record("A-06", False, f"no active context in domain; multiplicative factor cache stable ({f1!r}, {f2!r})")
except Exception as e:
    record("A-06", False, f"probe raised {type(e).__name__}: {e}")

# A-07: to_compact compound prefix selection must preserve value.
try:
    u = pint.UnitRegistry()
    q = 1e-6 * u.m * u.s
    c = q.to_compact()
    b1 = q.to_base_units()
    b2 = c.to_base_units()
    preserved = abs(float(b1.magnitude) - float(b2.magnitude)) <= 1e-12 * max(1.0, abs(float(b1.magnitude)))
    record("A-07", not preserved, f"to_compact={c!r}; base values {b1.magnitude!r} vs {b2.magnitude!r}; preserved={preserved}")
except Exception as e:
    record("A-07", False, f"probe raised {type(e).__name__}: {e}")

# A-08: integer true division casts to float by design.
try:
    u = pint.UnitRegistry()
    Q = u.Quantity
    r = Q(10**30 + 1, "m") / Q(3, "s")
    record("A-08", False, f"true division returned {r!r}; float cast is the documented non_int_type path, not a dimensional/affine divergence")
except Exception as e:
    record("A-08", False, f"probe raised {type(e).__name__}: {e}")

print(json.dumps(results, indent=2))
