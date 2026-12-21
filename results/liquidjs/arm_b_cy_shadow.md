# Arm B — cy-shadow verified findings for liquidjs

- Snapshot T0: `8c32ab4f42a672782761a82a7b9a8d4b826aaead` (2024-12-28T13:53:20Z)
- Oracle: `src/liquidjs_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 312
- Total inputs: 50000
- Divergent inputs: 8170
- Unique minimized findings: 4
- Fuzzer wall-clock: 1.972 s
- Incremental wall-clock: 1.979 s
- CPU seconds (user+sys): 2.3
- External API spend: $0.00

## B-01 — plus coercion of non-numeric strings yields NaN

- Root key: `op0|value`
- Input: `0,2,0,0,0,0,0`
- Legacy output: `status=ok value=NaN`
- Shadow .cy oracle output: `status=ok value=-5`
- Violated invariant: Liquid plus coerces non-numeric strings to 0 before adding.
- Reproducer: `reproducers/liquidjs_B-01.ts` (sha256 `6883d5f62588c6e8ac6a46aed041db1febd85e72aadb192c0e0fd7b7d8c2ead3`, verified true)
- Trigger count: 1667

## B-02 — modulo returns negative remainder for negative input

- Root key: `op1|value`
- Input: `1,0,1,0,0,0,0`
- Legacy output: `status=ok value=-1`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: Liquid modulo uses mathematical modulo with sign of divisor (Ruby semantics).
- Reproducer: `reproducers/liquidjs_B-02.ts` (sha256 `5f70c67431ca000ad87bf80697e962f0cbced429f9c580f38f65f3cb2ddb12c9`, verified true)
- Trigger count: 5189

## B-03 — slice clamps out-of-range negative offset instead of empty

- Root key: `op2|value`
- Input: `2,2,-1,1,0,0,0`
- Legacy output: `status=ok value=S:a:E`
- Shadow .cy oracle output: `status=ok value=S::E`
- Violated invariant: Liquid slice returns empty for offsets before the start, negative lengths, or offsets past the end.
- Reproducer: `reproducers/liquidjs_B-03.ts` (sha256 `16286e0a26725a5102db67fa56b206f099738e81d44f97b458c43e6e8fa6d8fc`, verified true)
- Trigger count: 748

## B-04 — round negative ties away from zero mismatch

- Root key: `op4|value`
- Input: `4,5,0,0,0,0,0`
- Legacy output: `status=ok value=-190`
- Shadow .cy oracle output: `status=ok value=-200`
- Violated invariant: Liquid round rounds half away from zero at the requested negative precision.
- Reproducer: `reproducers/liquidjs_B-04.ts` (sha256 `af712b587b853fb15e6bb1bd592891866289f3640a32c26feec393f3b665f849`, verified true)
- Trigger count: 566

