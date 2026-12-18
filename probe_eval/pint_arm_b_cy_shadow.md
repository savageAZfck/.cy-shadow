# Arm B — cy-shadow verified findings

- Total inputs: 122000
- Divergent inputs: 527
- Unique minimized findings: 3
- Fuzzer wall-clock: 37.157 s

## B-01 — Zero-exponent unit factor crashes parse_units instead of being dimensionless

- **Input**: `1,1,1,0,0,0,1,0,-2,0,0,0,0`
- **Legacy Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Parse-format-parse / dimensional canonicalization: u**0 is dimensionless and must parse without a KeyError or a zero-exponent unit key.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "meter**0"))
```

- Trigger count: 35
- Source: fuzzer+arm_a_replay

## B-02 — Offset-unit power 0 or 1 bypasses OffsetUnitCalculusError

- **Input**: `7,1,28,1,0,0,0,0,1,0,0,0,0`
- **Legacy Output**: `status=ok value=1 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: Offset-unit affine law: raising an offset unit to power 0 or 1 must raise OffsetUnitCalculusError; the __pow__ gate must be evaluated.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "degree_Celsius") ** 0)
```

- Trigger count: 22
- Source: fuzzer+arm_a_replay

## B-03 — Adding a plain zero scalar to a dimensioned quantity skips dimensional compatibility

- **Input**: `8,1,1,1,0,0,0,0,1,0,0,0,0`
- **Legacy Output**: `status=ok value=1 dims=[1, 0, 0, 0, 0, 0, 0]`
- **Shadow .cy Oracle Output**: `status=err value=0 dims=[0, 0, 0, 0, 0, 0, 0]`
- **Violated Invariant**: 7D dimensional conservation: adding a unitless scalar to a dimensioned quantity must raise DimensionalityError; zero does not erase dimension.
- **Minimized Reproducer**:

```python
import pint
u = pint.UnitRegistry(); Q = u.Quantity
print(Q(1, "meter") + 0)
```

- Trigger count: 473
- Source: fuzzer+arm_a_replay

