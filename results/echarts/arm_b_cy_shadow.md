# Arm B — cy-shadow verified findings for echarts

- Snapshot T0: `a93bfe98e5a07b3b72fad8d380dd77a94f06c519` (2024-12-30T17:48:20+08:00)
- Oracle: `src/echarts_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 1505
- Total inputs: 50000
- Divergent inputs: 4167
- Unique minimized findings: 1
- Fuzzer wall-clock: 0.860 s
- Incremental wall-clock: 0.867 s
- CPU seconds (user+sys): 0.93
- External API spend: $0.00

## B-01 — round decimal precision mismatch

- Root key: `op2|value`
- Input: `2,0,0,0,0,0,0`
- Legacy output: `status=ok value=1`
- Shadow .cy oracle output: `status=ok value=1.01`
- Violated invariant: round(x, precision) must round a decimal value to the nearest value at the requested precision.
- Reproducer: `reproducers/echarts_B-01.ts` (sha256 `b9a4f708731951a542c6c1e855dfa7059e0dcae8bb24c286946f77452504d10b`, verified true)
- Trigger count: 4167

