# Arm B — cy-shadow verified findings for jose

- Snapshot T0: `08be0340ea04eef260bfc206a7962011d1f9ba14` (2024-12-03T11:36:05+01:00)
- Oracle: `src/jose_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 274
- Total inputs: 50000
- Divergent inputs: 2000
- Unique minimized findings: 1
- Fuzzer wall-clock: 0.732 s
- Incremental wall-clock: 0.739 s
- CPU seconds (user+sys): 1.03
- External API spend: $0.00

## B-01 — base64url decode accepts invalid alphabet/padding

- Root key: `op1|status`
- Input: `1,5,0,0,0,0,0`
- Legacy output: `status=ok value=f9a6dc`
- Shadow .cy oracle output: `status=err:TypeError value=`
- Violated invariant: base64url.decode rejects non-base64url characters, padding and impossible lengths with TypeError.
- Reproducer: `reproducers/jose_B-01.ts` (sha256 `6ab94adfc693a109132b456f9b27dc30bbef5ad3186dd19389b53910e6005614`, verified true)
- Trigger count: 2000

