# pint cy-shadow A/B ablation v2 — full-surface scoring

## Reference set

- Window: 2025-01-01 to 2026-07-01 (inclusive)
- T0: `74b708661577623c0c288933d8ed6271f32a4b8b` (2024-12-27)
- Window-end commit: `7a927b45`
- Maintainer fix reference set: **25** commits (`probe_eval/pint_reference_fixes.json`)
- Arm B v2 oracle: 50 units, 343 API-surface entries (174 public methods, 100 dunders, 69 functions), 5 facets

## Ablation table

| Arm | Total findings | Matched maintainer fixes | Unmatched findings | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| A — baseline static audit | 8 | 0 | 8 | 0.000 | 0.000 | 0.000 |
| B v2 — cy-shadow full-surface | 12 | 9 | 3 | 0.750 | 0.360 | 0.486 |

## Delta

- Additional matched maintainer fixes from cy-shadow v2: **9**
- Additional verified root causes beyond Arm A candidates: **9**
- Arm A candidates verified by cy-shadow: **A-01, A-02, A-04**
- Arm A false positives eliminated: **A-03, A-05, A-06, A-07, A-08** (5 of 8)
- Precision delta: **0.750**
- Recall delta: **0.360**
- F1 delta: **0.486**

## Matched findings

| Finding | Root cause | Maintainer fix |
|---|---|---|
| B-01 | `context_active_default_args` | `829d4a29` — Support using extra arguments in coversion by default contexts (#2173) |
| B-02 | `decimal_affine_offset` | `7a927b45` — Fix offset (affine) unit conversion of Decimal magnitudes (#2305) (#2318) |
| B-03 | `from_tuple_invalid_units` | `5678aac8` — add units check in from_tuple() (#2203) |
| B-04 | `interp_left_right_order` | `3d86084d` — fix: flip left/right in np.interp wrapper (#2187) |
| B-05 | `log_addition` | `9ff42318` — improve logarithmic unit support (#2194) |
| B-07 | `offset_std_var_delta` | `a37b2e89` — delta units for std, var (#1992) |
| B-08 | `parse_expression_quantity` | `6049a9c5` — make parse_expression always return Quantity (#2260) |
| B-10 | `repr_eval_roundtrip` | `d7975c63` — Updating `repr` for various objects (#2293) |
| B-11 | `unit_string_alias_eq` | `af29dc01` — Fix Unit.__eq__ with strings by parsing via registry (#2292) |

## Unmatched findings (verified divergences, not fixed in window)

- **B-06** `offset_power_gate` — Offset-unit power 0 or 1 bypasses OffsetUnitCalculusError
- **B-09** `plain_zero_add` — Adding a plain zero scalar to a dimensioned quantity skips dimensional compatibility
- **B-12** `zero_exponent_parse_units` — Zero-exponent unit factor crashes parse_units instead of being dimensionless

## Time and CPU

| Metric | Arm A | Arm B v2 (incremental) |
|---|---:|---:|
| Wall clock | 70 s | 25.82 s |
| CPU (user+sys) | not instrumented | 25.85 s |

- Arm B v2 fuzzer: 162000 inputs, 46313 divergent inputs, 12 groups, 12 unique minimized findings.
- Arm B v2 oracle: `coyote-apple check` pass; `revcheck` max|Δ| 0.000000 pass.
- Wall-clock delta (Arm B v2 incremental minus Arm A): **-44.18 s**.

## Notes

- Both arms were frozen before any post-T0 commit was read.
- Arm B v2 expands the oracle to plain, nonmultiplicative, formatter, context and numpy facets and scans 343 public/dunder API entries.
- Arm B v2 matched 9 of the 25 maintainer fixes in the Jan 1, 2025 - Jul 1, 2026 window.
- The 3 unmatched Arm B v2 findings (offset power gate, plain zero add, zero-exponent parse_units) are verified semantic divergences from Arm A candidates A-01, A-02 and A-04; they are not fixed inside the scoring window.
- Arm B v2 eliminated 5 of 8 Arm A candidates as non-reproducible false positives and verified the remaining 3.
- No post-T0 history or network access was used during extraction, oracle construction or fuzzing.
