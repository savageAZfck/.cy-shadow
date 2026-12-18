# Arm B v2 — cy-shadow full-surface verified findings

- Total inputs: 162000
- Divergent inputs: 46313
- Unique minimized findings: 12
- Fuzzer wall-clock: 25.621 s

## B-01 — Extra arguments in active default context conversions are ignored

- **Root key**: `root:context_active_default_args`
- **Input**: `15,5,1,1,0,1,0,25,1,0,1,3,0,1,0,0,0`
- **Legacy Output**: `status=ok value=59958491.6 dims=[0, 0, -1, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=19986163.866666667 dims=[0, 0, -1, 0, 0, 0, 0]`
- **Violated Invariant**: Context transform law: spectroscopy [length]<->[frequency] uses value=c/n/value, including n passed to an active/default context conversion.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
with u.context("sp"):
    print(Q(500, "meter").to("hertz", n=2))
```

- Trigger count: 1704
- Source: fuzzer

## B-02 — Offset conversion with Decimal magnitude raises TypeError

- **Root key**: `root:decimal_affine_offset`
- **Input**: `9,273.15,49,1,0,1,0,28,1,0,1,0,0,0,2,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=425.3359999999999 dims=[0, 0, 0, 0, 1, 0, 0]`
- **Violated Invariant**: Affine temperature conversion law: to_reference(v)=v*scale+offset and from_reference(v)=(v-offset)/scale must apply to int, float and Decimal magnitudes, including Decimal non_int_type registries.
- **Minimized Reproducer**:

```python
import decimal
import pint
u = pint.UnitRegistry(non_int_type=decimal.Decimal); Q = u.Quantity
print(Q(10.0, "degree_Celsius").to("kelvin"))
```

- Trigger count: 6698
- Source: fuzzer

## B-03 — Quantity.from_tuple accepts an unknown unit without raising

- **Root key**: `root:from_tuple_invalid_units`
- **Input**: `19,0,35,1,0,1,0,0,1,0,1,0,0,1,0,0,0`
- **Legacy Output**: `status=ok value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Registry validation: Quantity.from_tuple must reject unknown unit names instead of constructing an invalid Quantity.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q.from_tuple((1, (("__invalid_unit_xyz__", 1),))))
```

- Trigger count: 3000
- Source: fuzzer

## B-04 — np.interp left/right endpoint bounds are swapped

- **Root key**: `root:interp_left_right_order`
- **Input**: `16,0,9,1,0,1,-5,1,1,0,1,0,0,0,0,0,0`
- **Legacy Output**: `status=ok value=0 dims=[1, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=-5 dims=[1, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Monotonic argument order: np.interp(x, xp, fp, left, right) must return left below xp[0] and right above xp[-1], with consistent units.
- **Minimized Reproducer**:

```python
import numpy as np
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(np.interp(Q(-1, "second"), Q([0, 10], "second"), Q([0, 100], "meter"), left=Q(-5, "meter"), right=Q(99, "meter")))
```

- Trigger count: 6472
- Source: fuzzer

## B-05 — Adding logarithmic dB units is rejected

- **Root key**: `root:log_addition`
- **Input**: `14,-20,44,1,0,1,-10,45,1,0,1,0,0,1,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=-30 dims=[2, 1, -3, 0, 0, 0, 0]`
- **Violated Invariant**: Logarithmic conversion law: Q_lin=scale*exp(ln(logbase)*Q_log/logfactor); adding a dimensionless dB ratio to dBm/dBW shifts the log level by the ratio value.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(10, "dB") + Q(5, "dBm"))
```

- Trigger count: 6000
- Source: fuzzer

## B-06 — Offset-unit power 0 or 1 bypasses OffsetUnitCalculusError

- **Root key**: `root:offset_power_gate`
- **Input**: `7,1,27,1,0,0,0,0,1,0,0,0,0,0,0,0,0`
- **Legacy Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Offset-unit affine law: raising an offset unit to power 0 or 1 must raise OffsetUnitCalculusError; the __pow__ gate must be evaluated.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "degree_Celsius") ** 0)
```

- Trigger count: 42
- Source: fuzzer+arm_a_replay

## B-07 — np.std/np.var on offset units raise instead of returning delta units

- **Root key**: `root:offset_std_var_delta`
- **Input**: `17,1,28,1,0,1,-10,0,1,0,1,1,0,0,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=9.336419753086421 dims=[0, 0, 0, 0, 2, 0, 0]`
- **Violated Invariant**: Delta semantics for offset units: std/var must use temperature differences, returning delta-kelvin (std) and delta-kelvin squared (var), not raise OffsetUnitCalculusError.
- **Minimized Reproducer**:

```python
import numpy as np
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(np.var(Q([0, 10], "degree_Celsius")))
```

- Trigger count: 6666
- Source: fuzzer

## B-08 — parse_expression returns a bare scalar instead of a dimensionless Quantity

- **Root key**: `root:parse_expression_quantity`
- **Input**: `12,0,0,1,0,1,0,0,1,0,1,0,0,0,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Registry API contract: parse_expression('1') must return a dimensionless Quantity, not a bare Python number.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry()
print(repr(u.parse_expression("1")))
```

- Trigger count: 3000
- Source: fuzzer

## B-09 — Adding a plain zero scalar to a dimensioned quantity skips dimensional compatibility

- **Root key**: `root:plain_zero_add`
- **Input**: `8,1,1,1,0,0,0,0,1,0,0,0,0,0,0,0,0`
- **Legacy Output**: `status=ok value=1 dims=[1, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: 7D dimensional conservation: adding a unitless scalar to a dimensioned quantity must raise DimensionalityError; zero does not erase dimension.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "meter") + 0)
```

- Trigger count: 664
- Source: fuzzer+arm_a_replay

## B-10 — repr(...) is not valid Python and fails eval round-trip

- **Root key**: `root:repr_eval_roundtrip`
- **Input**: `18,-10,27,1,0,1,0,0,1,0,1,0,0,0,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=1 dims=[0, 0, 0, 0, 1, 0, 0]`
- **Violated Invariant**: repr/parse symmetry: eval(repr(obj)) must reconstruct an equivalent Unit or Quantity.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry()
print(eval(repr(u.Unit("meter")), {"u": u, "pint": pint}))
```

- Trigger count: 6000
- Source: fuzzer

## B-11 — Unit string equality fails for aliases and is not symmetric

- **Root key**: `root:unit_string_alias_eq`
- **Input**: `11,0,46,1,0,1,0,0,1,0,1,0,0,0,0,0,0`
- **Legacy Output**: `status=ok value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Equality symmetry and aliasing: Unit(s) == s and s == Unit(s) must hold for canonical names and registered aliases; equality must not raise.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(u.Unit("decibelwatt") == "dBW", "dBW" == u.Unit("decibelwatt"))
```

- Trigger count: 6000
- Source: fuzzer

## B-12 — Zero-exponent unit factor crashes parse_units instead of being dimensionless

- **Root key**: `root:zero_exponent_parse_units`
- **Input**: `6,1,1,0,0,0,0,0,1,0,0,0,0,0,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Parse-format-parse / dimensional canonicalization: u**0 is dimensionless and must parse without a KeyError or a zero-exponent unit key.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "meter**0"))
```

- Trigger count: 70
- Source: fuzzer+arm_a_replay

