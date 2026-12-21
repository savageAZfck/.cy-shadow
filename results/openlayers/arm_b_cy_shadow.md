# Arm B — cy-shadow verified findings for openlayers

- Snapshot T0: `7c7701c4f90d8add552bf6cf09082bcd238c47aa` (2024-12-31T12:57:17+01:00)
- Oracle: `src/openlayers_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 936
- Total inputs: 50000
- Divergent inputs: 5420
- Unique minimized findings: 4
- Fuzzer wall-clock: 1.458 s
- Incremental wall-clock: 1.465 s
- CPU seconds (user+sys): 1.4
- External API spend: $0.00

## B-01 — coordinate.equals ignores length differences and is asymmetric

- Root key: `op0|value`
- Input: `0,0,0,0,0,0,1`
- Legacy output: `status=ok value=true`
- Shadow .cy oracle output: `status=ok value=false`
- Violated invariant: coordinate.equals(c1, c2) is true only when both coordinates have the same length and identical components.
- Reproducer: `reproducers/openlayers_B-01.ts` (sha256 `0bf9098ceba3e038272596760a96ff41db76119a92b846f1091ec63bdae62ced`, verified true)
- Trigger count: 2083

## B-02 — coordinate.wrapX leaves upper world boundary unwrapped

- Root key: `op1|value`
- Input: `1,10,0,0,0,0,0`
- Legacy output: `status=ok value=180,-10`
- Shadow .cy oracle output: `status=ok value=-180,-10`
- Violated invariant: coordinate.wrapX wraps x into the projection extent [minX, maxX), lower inclusive and upper exclusive.
- Reproducer: `reproducers/openlayers_B-02.ts` (sha256 `ef4eabb65d46fe1f06ee5d3ccaec64299bda14dc3d3d264ee9b8697a75cb63c7`, verified true)
- Trigger count: 521

## B-03 — linearRingLength returns NaN for empty linear ring

- Root key: `op2|value`
- Input: `2,0,0,0,0,0,0`
- Legacy output: `status=ok value=NaN`
- Shadow .cy oracle output: `status=ok value=0`
- Violated invariant: linearRingLength is zero for an empty linear ring and equals the exact closed perimeter for an axis-aligned rectangle.
- Reproducer: `reproducers/openlayers_B-03.ts` (sha256 `7edfd38bfb98886764fbea856b927652614be55e72d405bf79257f4d22e3c435`, verified true)
- Trigger count: 1191

## B-04 — Polyline encode/decode round-trip corrupts large magnitudes

- Root key: `op5|value`
- Input: `5,4,0,0,0,0,0`
- Legacy output: `status=ok value=[]`
- Shadow .cy oracle output: `status=ok value=[-100003,-100003]`
- Violated invariant: Polyline encodeFloats followed by decodeFloats round-trips integer coordinates exactly at the default 1e5 factor.
- Reproducer: `reproducers/openlayers_B-04.ts` (sha256 `68aea8a06795a82b192b4e232fc676c4134109f311118005ae54b58e20f0e35f`, verified true)
- Trigger count: 1625

