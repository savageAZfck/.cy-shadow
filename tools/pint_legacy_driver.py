#!/usr/bin/env python3
"""Legacy pint runtime bridge for the cy-shadow full-surface harness.

Reads the frozen T0 pint snapshot only. No network access, no git history.
Input line protocol (17 comma-separated fields):
  op,v1,a1,ae1,b1,be1,v2,a2,ae2,b2,be2,k,syn,flags,mag_kind,v3,v4
Output line protocol (11 whitespace-separated fields):
  L idx status value l m t i th n j
"""
import json
import math
import os
import sys
from decimal import Decimal

REPO = os.environ.get("PINT_REPO", "/tmp/cy_shadow_frozen/pint")
DEPS = os.environ.get("PINT_DEPS", "/tmp/probe_trial/pint_deps")
for p in (DEPS, REPO):
    if p and p not in sys.path:
        sys.path.insert(0, p)

import pint  # noqa: E402

try:
    import numpy as np  # noqa: E402
except Exception:
    np = None

DIM_KEYS = [
    "[length]",
    "[mass]",
    "[time]",
    "[current]",
    "[temperature]",
    "[substance]",
    "[luminosity]",
]


def dims7(q):
    d = q.dimensionality
    return [int(d.get(k, 0)) for k in DIM_KEYS]


def fmt_val(v):
    try:
        f = float(v)
    except Exception:
        return "nan"
    if math.isnan(f):
        return "nan"
    if math.isinf(f):
        return "inf" if f > 0 else "-inf"
    return format(f, ".17g")


def build_expr(a, ea, b, eb, names, syn):
    terms = []
    for uid, exp in ((a, ea), (b, eb)):
        if uid == 0:
            continue
        name = names[uid - 1]
        terms.append((name, int(exp)))
    if not terms:
        return ""

    def raw(name, exp):
        if syn == 3:
            return f"{name} ^ {exp}"
        if exp == 1:
            return name
        return f"{name}**{exp}"

    if syn == 0:
        return "*".join(raw(n, e) for n, e in terms)
    if syn == 1:
        return "*".join(f"({raw(n, e)})" for n, e in terms)
    if syn == 2:
        pos = [raw(n, e) for n, e in terms if e >= 0]
        neg = [f"{n}**{abs(e)}" if abs(e) != 1 else n for n, e in terms if e < 0]
        if pos and neg:
            return "(" + "*".join(pos) + ")/(" + "*".join(neg) + ")"
        if neg:
            return "1/(" + "*".join(neg) + ")"
        return "(" + "*".join(pos) + ")"
    return " * ".join(f"( {raw(n, e)} )" for n, e in terms)


def close(a, b):
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


FORMAT_SPECS = ["", ".2f", ".3e", "~P", "P", "D"]
PARSE_EXPR_STRINGS = ["1", "1.0", "2.5", "0", "-3.5"]


def main():
    if len(sys.argv) != 4:
        print("usage: pint_legacy_driver.py <manifest.json> <inputs.txt> <outputs.txt>", file=sys.stderr)
        return 2
    manifest_path, inputs_path, outputs_path = sys.argv[1:4]
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    units = sorted(manifest["units"], key=lambda x: x["id"])
    names = [u["name"] for u in units]
    by_id = {u["id"]: u for u in units}
    ureg = pint.UnitRegistry()
    Q = ureg.Quantity
    ud_decimal = None
    out = []
    with open(inputs_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    for idx, line in enumerate(lines):
        if not line.strip():
            continue
        p = line.split(",")
        status = "ok"
        val = 0.0
        dims = [0] * 7
        try:
            op = int(p[0])
            v1 = float(p[1])
            a1, ae1, b1, be1 = int(p[2]), int(p[3]), int(p[4]), int(p[5])
            v2 = float(p[6])
            a2, ae2, b2, be2 = int(p[7]), int(p[8]), int(p[9]), int(p[10])
            k = int(p[11])
            syn = int(p[12])
            flags = int(p[13]) if len(p) > 13 else 0
            mag_kind = int(p[14]) if len(p) > 14 else 0
            v3 = float(p[15]) if len(p) > 15 else 0.0
            v4 = float(p[16]) if len(p) > 16 else 0.0
            expr_a = build_expr(a1, ae1, b1, be1, names, syn)
            expr_b = build_expr(a2, ae2, b2, be2, names, syn)
            name_a = names[a1 - 1] if a1 > 0 else ""
            name_b = names[a2 - 1] if a2 > 0 else ""
            if op == 0:
                q = Q(v1, expr_a)
                r = q.to(expr_b)
                val = float(r.magnitude)
                dims = dims7(r)
            elif op == 1:
                r = Q(v1, expr_a) * Q(v2, expr_b)
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 2:
                r = Q(v1, expr_a) / Q(v2, expr_b)
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 3:
                r = Q(v1, expr_a) ** k
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 4:
                r = Q(v1, expr_a) + Q(v2, expr_b)
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 5:
                r = Q(v1, expr_a) - Q(v2, expr_b)
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 6:
                q = Q(v1, expr_a)
                s = str(q.units)
                q2 = Q(q.magnitude, s)
                b1q = q.to_base_units()
                b2q = q2.to_base_units()
                if dims7(b1q) != dims7(b2q) or not close(float(b1q.magnitude), float(b2q.magnitude)):
                    status = "err"
                else:
                    val = float(b2q.magnitude)
                    dims = dims7(b2q)
            elif op == 7:
                q = Q(v1, expr_a)
                r = q ** k
                val = float(r.magnitude)
                dims = dims7(r)
            elif op == 8:
                q = Q(v1, expr_a)
                r = q + v2
                b = r.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 9:
                if mag_kind == 2:
                    if ud_decimal is None:
                        ud_decimal = pint.UnitRegistry(non_int_type=Decimal)
                    qd = ud_decimal.Quantity(float(v1), expr_a).to(expr_b)
                    val = float(qd.magnitude)
                    dims = dims7(qd)
                else:
                    q = Q(Decimal(p[1]), expr_a).to(expr_b)
                    val = float(q.magnitude)
                    dims = dims7(q)
            elif op == 10:
                spec = FORMAT_SPECS[syn % len(FORMAT_SPECS)]
                q = Q(v1, expr_a)
                s = format(q, spec)
                q2 = ureg.parse_expression(s)
                if not isinstance(q2, Q):
                    status = "err"
                else:
                    b = q2.to_base_units()
                    val = float(b.magnitude)
                    dims = dims7(b)
            elif op == 11:
                aliases = by_id.get(a1, {}).get("aliases", [])
                if not aliases:
                    status = "err"
                else:
                    canonical = names[a1 - 1]
                    alias = aliases[syn % len(aliases)]
                    obj = ureg.Unit(canonical)
                    ok = bool(obj == alias) and bool(alias == obj)
                    val = 1.0 if ok else 0.0
            elif op == 12:
                s = PARSE_EXPR_STRINGS[syn % len(PARSE_EXPR_STRINGS)]
                r = ureg.parse_expression(s)
                if isinstance(r, Q) and r.dimensionless:
                    val = float(r.magnitude)
                else:
                    status = "err"
            elif op == 13:
                if flags == 0:
                    q = Q(float("nan"), name_a).to(name_b)
                    val = float(q.magnitude)
                    dims = dims7(q)
                else:
                    r = Q(float("nan"), name_a) / Q(float("nan"), name_a)
                    val = float(r.magnitude)
                    dims = dims7(r)
            elif op == 14:
                if flags == 0:
                    r = Q(v1, name_a).to(name_b)
                    val = float(r.magnitude)
                    dims = dims7(r)
                elif flags == 1:
                    r = Q(v1, name_a) + Q(v2, name_b)
                    val = float(r.magnitude)
                    dims = dims7(r)
                elif flags == 2:
                    r = Q(v1, name_a) - Q(v2, name_b)
                    val = float(r.magnitude)
                    dims = dims7(r)
                else:
                    status = "err"
            elif op == 15:
                q = Q(v1, name_a)
                if flags == 0:
                    if k > 0:
                        r = q.to(name_b, "sp", n=k)
                    else:
                        r = q.to(name_b, "sp")
                elif flags == 1:
                    # Active default context plus extra conversion kwargs.
                    with ureg.context("sp"):
                        if k > 0:
                            r = q.to(name_b, n=k)
                        else:
                            r = q.to(name_b)
                else:
                    if k > 0:
                        with ureg.context("sp", n=k):
                            r = q.to(name_b)
                    else:
                        with ureg.context("sp"):
                            r = q.to(name_b)
                val = float(r.magnitude)
                dims = dims7(r)
            elif op == 16:
                if np is None:
                    status = "err"
                else:
                    xq = Q(-1.0 if k == 0 else 11.0, name_a)
                    xp = Q([0.0, 10.0], name_a)
                    fp = Q([0.0, 100.0], name_b)
                    left = Q(v2, name_b)
                    right = Q(v3, name_b)
                    r = np.interp(xq, xp, fp, left=left, right=right)
                    b = r.to_base_units()
                    val = float(b.magnitude)
                    dims = dims7(b)
            elif op == 17:
                if np is None:
                    status = "err"
                else:
                    q = Q([v1, v2], name_a)
                    if flags == 0:
                        r = np.std(q) if k == 0 else np.var(q)
                    else:
                        r = q.std() if k == 0 else q.var()
                    b = r.to_base_units()
                    val = float(b.magnitude)
                    dims = dims7(b)
            elif op == 18:
                if flags == 0:
                    obj = ureg.Unit(name_a)
                    r = eval(repr(obj), {"u": ureg, "pint": pint})
                    q = Q(1, r)
                else:
                    obj = Q(v1, name_a)
                    q = eval(repr(obj), {"u": ureg, "pint": pint})
                b = q.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 19:
                if flags == 1:
                    r = Q.from_tuple((v1, (("__invalid_unit_xyz__", 1),)))
                    status = "ok"
                    val = 0.0
                    dims = [0] * 7
                else:
                    r = Q.from_tuple((v1, ((name_a, 1),)))
                    b = r.to_base_units()
                    val = float(b.magnitude)
                    dims = dims7(b)
            elif op == 20:
                q = Q(v1, name_a)
                c = q.to_compact()
                b = c.to_base_units()
                val = float(b.magnitude)
                dims = dims7(b)
            elif op == 21:
                q = Q(Decimal(p[1]), expr_a).to(expr_b)
                val = float(q.magnitude)
                dims = dims7(q)
            else:
                status = "err"
        except Exception:
            status = "err"
            val = 0.0
            dims = [0] * 7
        out.append(f"L {idx} {status} {fmt_val(val)} " + " ".join(str(x) for x in dims))
    with open(outputs_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + ("\n" if out else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
