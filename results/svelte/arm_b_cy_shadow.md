# Arm B — cy-shadow verified findings for svelte

- Snapshot T0: `32348a5387ed8607e4bd688eddd3aa87c17abc21` (2024-12-28T21:59:21Z)
- Oracle: `src/svelte_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 1898
- Total inputs: 50000
- Divergent inputs: 4515
- Unique minimized findings: 3
- Fuzzer wall-clock: 1.099 s
- Incremental wall-clock: 1.107 s
- CPU seconds (user+sys): 0.82
- External API spend: $0.00

## B-01 — is_void fails to classify mixed-case void element names

- Root key: `op1|value`
- Input: `1,5,0,0,0,0,0`
- Legacy output: `status=ok value=0`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: HTML void element names are case-insensitive; is_void('BR') must equal is_void('br').
- Reproducer: `reproducers/svelte_B-01.ts` (sha256 `1a4cb2bf555a97e2719ea810f4173a6d28c4bc63bec94e7f61d5e782e0bb0ffe`, verified true)
- Trigger count: 1042

## B-02 — list formats empty array as ' or undefined'

- Root key: `op2|value`
- Input: `2,0,0,0,0,0,0`
- Legacy output: `status=ok value=S:_or_undefined:E`
- Shadow .cy oracle output: `status=ok value=S::E`
- Violated invariant: list([]) must return an empty string; non-empty lists join with conjunction.
- Reproducer: `reproducers/svelte_B-02.ts` (sha256 `7c3ae7dd66536e1ddfeb657fbf9a5e43f9e6f69d025e950b3054076d81eac00f`, verified true)
- Trigger count: 2084

## B-03 — find_matching_bracket treats division slash as a regex literal

- Root key: `op3|value`
- Input: `3,2,0,0,0,0,0`
- Legacy output: `status=ok value=-1`
- Shadow .cy oracle output: `status=ok value=6`
- Violated invariant: find_matching_bracket must ignore brackets inside strings/comments/regexes but not swallow a closing bracket after a division operator.
- Reproducer: `reproducers/svelte_B-03.ts` (sha256 `c081a885fdd9f902540cee3767444db2e563fc113a57ec0c526f449683b75ec6`, verified true)
- Trigger count: 1389

