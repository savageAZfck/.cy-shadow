# Arm B — cy-shadow verified findings for sqlglot

- Snapshot T0: `72c78d182040e445c1944b70d72a40b932cad512` (2024-12-26T19:59:32+02:00)
- Oracle: `src/sqlglot_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 2229
- Total inputs: 50000
- Divergent inputs: 28334
- Unique minimized findings: 5
- Fuzzer wall-clock: 9.023 s
- Incremental wall-clock: 9.032 s
- CPU seconds (user+sys): 8.51
- External API spend: $0.00

## B-01 — subsecond_precision misclassifies six-digit fractional timestamps with leading/trailing zeros

- Root key: `op0|value`
- Input: `0,2,0,0,0,0,0`
- Legacy output: `status=ok value=3`
- Shadow .cy oracle output: `status=ok value=6`
- Violated invariant: A timestamp literal with any nonzero fractional microseconds must report precision 6; a 3-digit fraction reports 3 and no fraction reports 0.
- Reproducer: `reproducers/sqlglot_B-01.py` (sha256 `571cea37f58450d69963e326c0723ae933c5406042d994cd07cdccf4d6c0174e`, verified true)
- Trigger count: 5833

## B-02 — dict_depth follows only the first dictionary value and under-reports mixed nesting

- Root key: `op1|value`
- Input: `1,2,0,0,0,0,0`
- Legacy output: `status=ok value=2`
- Shadow .cy oracle output: `status=ok value=3`
- Violated invariant: dict_depth returns the maximum nesting depth across every value in the dictionary.
- Reproducer: `reproducers/sqlglot_B-02.py` (sha256 `bdf57a489eafc3d7f1cd26617d8fc31704851b08c73d0d218751e09db5258d8a`, verified true)
- Trigger count: 4167

## B-03 — JSONPath bracket union drops zero indices after a comma

- Root key: `op2|value`
- Input: `2,0,0,0,0,0,0`
- Legacy output: `status=ok value='$[1]'`
- Shadow .cy oracle output: `status=ok value=$[1,0]`
- Violated invariant: A bracket list in a JSONPath must preserve every listed index, including zero, and serialize all of them in order.
- Reproducer: `reproducers/sqlglot_B-03.py` (sha256 `ca59ee1c14e8f2e2cb51781abdd14b3566e1d76be4c674c68beef98b4caeda53`, verified true)
- Trigger count: 10000

## B-04 — CAST of non-empty false-like strings to BOOLEAN yields true

- Root key: `op3|value`
- Input: `3,0,0,0,0,0,0`
- Legacy output: `status=ok value=true`
- Shadow .cy oracle output: `status=ok value=false`
- Violated invariant: Casting 'false', 'FALSE', '0', or 'False' to BOOLEAN must return false; only 'true', 'TRUE', and '1' return true.
- Reproducer: `reproducers/sqlglot_B-04.py` (sha256 `8f24cc7313c700130eb274cebee3d5693618596ba9c8a285ceb1e439f6dce451`, verified true)
- Trigger count: 5000

## B-05 — ensure_column_mapping raises IndexError instead of ValueError for malformed column strings

- Root key: `op4|status`
- Input: `4,0,0,0,0,0,0`
- Legacy output: `status=err:IndexError value=`
- Shadow .cy oracle output: `status=err:ValueError value=`
- Violated invariant: A malformed column mapping string raises ValueError consistently; valid entries parse into name/type pairs stripped of whitespace.
- Reproducer: `reproducers/sqlglot_B-05.py` (sha256 `d601fc9ee2bdd63798275ddea509e02f6474745184d4c4ab6d4b289844e06ff7`, verified true)
- Trigger count: 3334

