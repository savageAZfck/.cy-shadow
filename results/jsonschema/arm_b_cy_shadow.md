# Arm B — cy-shadow verified findings for jsonschema

- Snapshot T0: `1835a08f612ac37c4c0621f09f9b06a67065b52d` (2024-12-28T16:56:35-05:00)
- Oracle: `src/jsonschema_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 231
- Total inputs: 50000
- Divergent inputs: 2183
- Unique minimized findings: 2
- Fuzzer wall-clock: 2.426 s
- Incremental wall-clock: 2.436 s
- CPU seconds (user+sys): 2.42
- External API spend: $0.00

## B-01 — multipleOf rejects exact decimal multiples

- Root key: `op0|value`
- Input: `0,0,0,0,0,0,0`
- Legacy output: `status=ok value=0`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: JSON Schema multipleOf must accept values that are exact decimal multiples of the divisor.
- Reproducer: `reproducers/jsonschema_B-01.py` (sha256 `b9c46a7cdf3aa593a7d1832d67333e123e363ceff717a67ac69c92e3af1e3e34`, verified true)
- Trigger count: 887

## B-02 — unevaluatedProperties/additionalProperties evaluation mismatch

- Root key: `op1|value`
- Input: `1,1,1,0,0,0,0`
- Legacy output: `status=ok value=0`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: additionalProperties schema evaluates matched properties; unevaluatedProperties must obey that evaluation.
- Reproducer: `reproducers/jsonschema_B-02.py` (sha256 `133531216226b13fb45a8f26f720b8cb69ed48c6608cbaf4ca5c49ffedced2c2`, verified true)
- Trigger count: 1296

