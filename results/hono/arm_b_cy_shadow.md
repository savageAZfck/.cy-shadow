# Arm B — cy-shadow verified findings for hono

- Snapshot T0: `1e629125d43653d0bab055aad6350cde69bbaca2` (2024-12-28T16:45:33+09:00)
- Oracle: `src/hono_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 597
- Total inputs: 50000
- Divergent inputs: 12710
- Unique minimized findings: 4
- Fuzzer wall-clock: 1.219 s
- Incremental wall-clock: 1.226 s
- CPU seconds (user+sys): 1.04
- External API spend: $0.00

## B-01 — MIME getExtension(getMimeType(name)) round-trip mismatch

- Root key: `op0|value`
- Input: `0,0,0,0,0,0,0`
- Legacy output: `status=ok value=undefined`
- Shadow .cy oracle output: `status=ok value=html`
- Violated invariant: For every extension in the MIME table, getExtension(getMimeType('file.'+ext)) must return that extension.
- Reproducer: `reproducers/hono_B-01.ts` (sha256 `0287e8977418abfcc1a88251882a7b7d159898c00b1c619fa907952a324a3662`, verified true)
- Trigger count: 3335

## B-02 — Accept quality parameter with leading whitespace parsed as q=1

- Root key: `op1|value`
- Input: `1,0,0,0,0,0,0`
- Legacy output: `status=ok value=100,100`
- Shadow .cy oracle output: `status=ok value=80,50`
- Violated invariant: A media-range quality parameter must be parsed from the trimmed parameter text so '; q=0.8' gives quality 0.8.
- Reproducer: `reproducers/hono_B-02.ts` (sha256 `f63f9f3dc9a8873569fcd90306885d92d47300f2beff46883a96c5f8542f8d43`, verified true)
- Trigger count: 6250

## B-03 — getQueryParam optimized boundary lookup mismatch

- Root key: `op2|value`
- Input: `2,0,0,0,0,0,0`
- Legacy output: `status=ok value=`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: getQueryParam(url, key) must only match key at a real parameter boundary, not a '?' inside another value.
- Reproducer: `reproducers/hono_B-03.ts` (sha256 `803f77cc6c368d41c067a33cdffbb5881944640d0ca59d97c334cd66b5a95dab`, verified true)
- Trigger count: 2084

## B-04 — IPv6 normalized binary round-trip mismatch

- Root key: `op4|value`
- Input: `4,6,0,0,0,0,0`
- Legacy output: `status=ok value=:`
- Shadow .cy oracle output: `status=ok value=::`
- Violated invariant: Converting a valid IPv6 address to binary and back must preserve its canonical compressed form.
- Reproducer: `reproducers/hono_B-04.ts` (sha256 `cf686e9aae9c177c913b69dbe1d71ebeca2832719fb9b68a42533e631ea944f3`, verified true)
- Trigger count: 1041

