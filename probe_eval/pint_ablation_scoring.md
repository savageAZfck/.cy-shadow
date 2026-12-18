# pint cy-shadow A/B ablation — scoring

## Reference set

- Window: 2025-01-01 to 2026-07-01 (inclusive)
- T0: `74b708661577623c0c288933d8ed6271f32a4b8b` (2024-12-27)
- Window-end commit: `7a927b45`
- Maintainer fix reference set: **25** commits (`probe_eval/pint_reference_fixes.json`)

## Ablation table

| Arm | Total findings | Matched maintainer fixes | Unmatched findings | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| A — baseline static audit | 8 | 0 | 8 | 0.000 | 0.000 | 0.000 |
| B — cy-shadow differential | 3 | 0 | 3 | 0.000 | 0.000 | 0.000 |

## Delta

- Additional matched maintainer fixes from cy-shadow: **0**
- Additional verified semantic divergences beyond Arm A candidates: **0**
- Arm A candidates verified by cy-shadow: **A-01, A-02, A-04**
- Arm A false positives eliminated: **A-03, A-05, A-06, A-07, A-08** (5 of 8)
- Arm B verified findings: **B-01, B-02, B-03** (all map to Arm A candidates)
- Precision delta: **0.000**
- Recall delta: **0.000**
- F1 delta: **0.000**

## Time and CPU

| Metric | Arm A | Arm B (incremental) |
|---|---:|---:|
| Wall clock | 70 s | 37.31 s |
| CPU (user+sys) | not instrumented | 37.03 s |

- Arm B fuzzer: 122000 inputs, 527 divergent inputs, 6 groups, 3 unique minimized findings.
- Arm B oracle: `coyote-apple check` pass; `revcheck` max|Δ| 0.000000 pass.
- Wall-clock delta (Arm B incremental minus Arm A): **-32.69 s**.

## Window-end reproducibility

At commit `7a927b45` (last commit in window):

- B-01 zero exponent: still raises KeyError: meter
- B-02 offset power: still returns 1 dimensionless for Q(1, degree_Celsius) ** 0
- B-03 plain zero add: still returns 1 meter for Q(1, meter) + 0

## Notes

- Both arms were frozen before any post-T0 commit was read.
- No finding from either arm matches a maintainer fix inside the Jan 1, 2025 - Jul 1, 2026 window; precision, recall and F1 are 0.0 for both arms.
- All three Arm B verified divergences still reproduce at window-end commit 7a927b45, so they are not fixed inside the scoring window.
- Arm B eliminated 5 of 8 Arm A candidates as non-reproducible false positives and verified the remaining 3.
- Arm B found no additional root cause beyond the Arm A candidate list; all 3 verified findings map to Arm A candidates A-01, A-02 and A-04.
