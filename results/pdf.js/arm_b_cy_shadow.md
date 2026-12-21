# Arm B — cy-shadow verified findings for pdf.js

- Snapshot T0: `f9bea397f817100a186d0ced2aa3d4b85813b637` (2024-12-31T16:26:13+01:00)
- Oracle: `src/pdf.js_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 3
- Total inputs: 50000
- Divergent inputs: 22897
- Unique minimized findings: 4
- Fuzzer wall-clock: 1.258 s
- Incremental wall-clock: 1.265 s
- CPU seconds (user+sys): 1.09
- External API spend: $0.00

## B-01 — escapePDFName emits unpadded single-digit hex escapes

- Root key: `op0|value`
- Input: `0,0,0,0,3,0,0`
- Legacy output: `status=ok value=S:AAA#1:E`
- Shadow .cy oracle output: `status=ok value=S:AAA#01:E`
- Violated invariant: PDF name escaping must encode escaped bytes as two lowercase hex digits after #.
- Reproducer: `reproducers/pdf.js_B-01.ts` (sha256 `abc77f97ea27928e49a30425f7e70ec74db457d741279b0f494ad005467e978b`, verified true)
- Trigger count: 6084

## B-02 — bytesToString rejects large plain arrays with TypeError

- Root key: `op1|status`
- Input: `1,0,0,0,0,0,0`
- Legacy output: `status=err:TypeError value=`
- Shadow .cy oracle output: `status=ok value=8192:0:0`
- Violated invariant: bytesToString must accept plain arrays of byte values just like small array-like inputs.
- Reproducer: `reproducers/pdf.js_B-02.ts` (sha256 `54527e706ba397a1d8082ee0a7cb01a40939cab474cad79724fac293ec931361`, verified true)
- Trigger count: 8334

## B-03 — MurmurHash3_64 streaming update differs from one-shot digest

- Root key: `op2|value`
- Input: `2,1,0,1,0,0,1`
- Legacy output: `status=ok value=0`
- Shadow .cy oracle output: `status=ok value=1`
- Violated invariant: MurmurHash3_64 must produce the same digest whether input is supplied in one update or split updates.
- Reproducer: `reproducers/pdf.js_B-03.ts` (sha256 `7a79a5064f49156aaeb7a35b82186895d9b7ca69d7e30e14c3dcd52422ad6aca`, verified true)
- Trigger count: 5701

## B-04 — getRotationMatrix throws for identity rotations 0 and 360

- Root key: `op3|status`
- Input: `3,0,0,0,0,0,0`
- Legacy output: `status=err:Error value=`
- Shadow .cy oracle output: `status=ok value=1,0,0,1,0,0`
- Violated invariant: getRotationMatrix(0/360, w, h) must return the identity matrix [1,0,0,1,0,0].
- Reproducer: `reproducers/pdf.js_B-04.ts` (sha256 `18eafc3a4b75414d8e99f1c339004845b10d4ce522c4993f7e385a0b5c43bb50`, verified true)
- Trigger count: 2778

