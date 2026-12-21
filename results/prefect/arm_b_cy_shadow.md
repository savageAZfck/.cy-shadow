# Arm B — cy-shadow verified findings for prefect

- Snapshot T0: `5f5e4a6c0a605feb34463867bbf10f8075a9b9e3` (2024-12-31T15:21:32-06:00)
- Oracle: `src/prefect_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 7936
- Total inputs: 50000
- Divergent inputs: 6673
- Unique minimized findings: 2
- Fuzzer wall-clock: 1.876 s
- Incremental wall-clock: 1.886 s
- CPU seconds (user+sys): 1.77
- External API spend: $0.00

## B-01 — get_from_dict numeric-string key lookup mismatch

- Root key: `op0|value`
- Input: `0,0,-1,0,0,0,0`
- Legacy output: `status=ok value=-3`
- Shadow .cy oracle output: `status=ok value=0`
- Violated invariant: get_from_dict resolves dictionary keys by their actual key values, including numeric strings.
- Reproducer: `reproducers/prefect_B-01.py` (sha256 `8e083c3423c5593606b6433e99b5688526dcc2b06dc9030d2ced7309bb77a518`, verified true)
- Trigger count: 2998

## B-02 — extract_instances empty result mismatch

- Root key: `op1|status`
- Input: `1,0,0,0,0,0,0`
- Legacy output: `status=err:KeyError value=`
- Shadow .cy oracle output: `status=ok value=0:`
- Violated invariant: extract_instances returns a list of matching instances, or [] when no object matches the single requested type.
- Reproducer: `reproducers/prefect_B-02.py` (sha256 `0319023f5c73247988f58827068a1aa9c910dc13673b8545a9e7590f25f5d970`, verified true)
- Trigger count: 3675

