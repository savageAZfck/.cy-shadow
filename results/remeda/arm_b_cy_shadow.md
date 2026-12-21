# Arm B — cy-shadow verified findings for remeda

- Snapshot T0: `fc2fd7e2f2ef0acabc5eba1185b2fc19f537eb6f` (2024-12-23T08:14:05+02:00)
- Oracle: `src/remeda_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 527
- Total inputs: 50000
- Divergent inputs: 3394
- Unique minimized findings: 1
- Fuzzer wall-clock: 0.591 s
- Incremental wall-clock: 0.598 s
- CPU seconds (user+sys): 0.84
- External API spend: $0.00

## B-01 — difference preserves removed duplicates

- Root key: `op1|value`
- Input: `1,0,0,0,0,0,0`
- Legacy output: `status=ok value=[0,0]`
- Shadow .cy oracle output: `status=ok value=[]`
- Violated invariant: difference returns the elements of the first array not present in the second, preserving order and duplicates of kept elements.
- Reproducer: `reproducers/remeda_B-01.ts` (sha256 `1e71bb0227754c86cb3d157a392a5f317612689f31858f072d8249bb588d9bbc`, verified true)
- Trigger count: 3394

