# PROBE Half 1 Scorecard — Arm A vs Arm B

- Generated: 2026-12-21T18:51:21Z
- Scope: 9 new compact repositories run for Half 1 + locked pint v2 artifacts imported without re-running pint (10 repositories total).
- Strict PROBE rule: an unmatched finding is a false positive.

## Fail-closed attestation

- All 9 new repositories have SHA-256-sealed `arm_a_baseline.json` and `arm_b_cy_shadow.json`; every seal verified before scoring.
- Frozen T0 snapshots: no `.git`; SHA-256 tree matches each `manifests/<repo>.meta.json`.
- Every Arm B oracle passed `coyote-apple check` and `coyote-apple revcheck --tol 0` with `max_diff: 0.000000`.
- Every Arm B run used >= 50,000 differential fuzz inputs, verified every finding with a standalone reproducer, and spent $0 on external APIs.
- `ground_truth/` stayed mode `000` (read-denied under sandbox) until this scoring script had verified all 18 new seals; the script then ran `chmod -R u+rX ground_truth/` (`ground_truth` mode after unlock: `0o500`).
- Locked pint artifacts (`pint_arm_a_baseline.json`, `pint_arm_b_cy_shadow_v2.json`, `pint_ablation_scoring_v2.json`, `pint_reference_fixes.json`) were SHA-256 verified and imported directly; pint was not re-run.
- Liquidjs and mathjs Arm B oracles were rebuilt from `manifests/<repo>.interface.json` only (T0 public exports) after the quarantine recovery step, then re-fuzzed and re-sealed.

## Aggregate — 10 Half 1 repositories

| Metric | Arm A (baseline static audit) | Arm B (.cy-shadow oracle + fuzzing) | Delta (B - A) |
|---|---:|---:|---:|
| Findings | 96 | 21 | -75 |
| Matched Reference Bugs | 9 | 13 | +4 |
| Precision % | 9.4% | 61.9% | +52.5 pts |
| Recall % | 2.3% | 3.3% | +1.0 pts |
| F1 % | 3.7% | 6.3% | +2.6 pts |
| Baseline False Positives Eliminated | — | 81 | +81 |
| Wall-Clock Time (s) | 2746.00 | 36.76 | -2709.24 |
| CPU Seconds | n/a (not instrumented) | 38.54 | n/a |
| API Cost | $0.00 | $0.00 | $0.00 |

- Reference fix commits across the 10 repositories: **394** (9 new: 369 + pint locked: 25).
- Total differential fuzz inputs in Arm B: **612000** (9 new x 50,000 + locked pint 162,000).

## Per-repository scorecard

| Repository | Language | Ref fixes | Arm | Findings | Matched Ref Bugs | Precision % | Recall % | F1 % | Baseline FP Eliminated | Wall-Clock (s) | CPU (s) | API Cost |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| networkx | Python | 83 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 275.00 | n/a | $0.00 |
| networkx | Python | 83 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 10 | 1.19 | 1.29 | $0.00 |
| opshin | Python | 92 | A | 10 | 1 | 10.0% | 1.1% | 2.0% | — | 341.00 | n/a | $0.00 |
| opshin | Python | 92 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 9 | 1.82 | 1.79 | $0.00 |
| pygments | Python | 43 | A | 10 | 2 | 20.0% | 4.7% | 7.5% | — | 348.00 | n/a | $0.00 |
| pygments | Python | 43 | B | 1 | 0 | 0.0% | 0.0% | 0.0% | 8 | 0.93 | 0.95 | $0.00 |
| jsonschema | Python | 8 | A | 8 | 1 | 12.5% | 12.5% | 12.5% | — | 261.00 | n/a | $0.00 |
| jsonschema | Python | 8 | B | 2 | 1 | 50.0% | 12.5% | 20.0% | 6 | 2.44 | 2.42 | $0.00 |
| remeda | TypeScript | 40 | A | 10 | 1 | 10.0% | 2.5% | 4.0% | — | 366.00 | n/a | $0.00 |
| remeda | TypeScript | 40 | B | 1 | 0 | 0.0% | 0.0% | 0.0% | 9 | 0.60 | 0.84 | $0.00 |
| liquidjs | TypeScript | 32 | A | 10 | 3 | 30.0% | 9.4% | 14.3% | — | 393.00 | n/a | $0.00 |
| liquidjs | TypeScript | 32 | B | 4 | 3 | 75.0% | 9.4% | 16.7% | 6 | 1.98 | 2.30 | $0.00 |
| jose | TypeScript | 7 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 302.00 | n/a | $0.00 |
| jose | TypeScript | 7 | B | 1 | 0 | 0.0% | 0.0% | 0.0% | 9 | 0.74 | 1.03 | $0.00 |
| msgpack-javascript | TypeScript | 10 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 226.00 | n/a | $0.00 |
| msgpack-javascript | TypeScript | 10 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 10 | 0.48 | 0.65 | $0.00 |
| mathjs | JavaScript | 54 | A | 10 | 1 | 10.0% | 1.9% | 3.1% | — | 164.00 | n/a | $0.00 |
| mathjs | JavaScript | 54 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 9 | 0.77 | 1.42 | $0.00 |
| pint (locked) | Python | 25 | A | 8 | 0 | 0.0% | 0.0% | 0.0% | — | 70.00 | n/a | $0.00 |
| pint (locked) | Python | 25 | B | 12 | 9 | 75.0% | 36.0% | 48.6% | 5 | 25.82 | 25.85 | $0.00 |

Notes:
- Wall-Clock for Arm B is the incremental oracle-check + fuzz wall clock recorded by the Arm B bundle (pint: locked incremental total).
- Arm A CPU was not instrumented, same as the locked pint baseline.
- Baseline False Positives Eliminated = Arm A candidates neither matched to a reference fix nor verified by an Arm B finding (pint value imported from locked v2 delta).

## Matched and unmatched findings

### networkx

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **10**
- Seals: Arm A `cfe30e936420fa90...`, Arm B `60f0e8f02f42a775...` (verified)

### opshin

Arm A matched reference fixes:
- `A-05` — Chained comparison rewrite evaluates the middle operand twice -> commit `8a5d72527e` (Fix an issue in chained comparisons (#488))

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **9**
- Seals: Arm A `98b34a5cc68f9941...`, Arm B `99773112f32027b6...` (verified)

### pygments

Arm A matched reference fixes:
- `A-01` — guess_decode computes the preferred locale encoding but decodes with the default UTF-8 codec again -> commit `e9b5e6e877` (Fix guess_decode to actually use the locale's preferred encoding (#3042))
- `A-04` — Terminal256 xterm-256 palette table is truncated and shifted for cube and grayscale indices -> commit `f0c819a69b` (Fix xterm-256 color table: wrong cube count and missing grayscale entries (#3043))

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`
- Baseline false positives eliminated: **8**
- Seals: Arm A `a903a239eb4042a6...`, Arm B `22c04e7ba8a63f71...` (verified)

### jsonschema

Arm A matched reference fixes:
- `A-02` — unevaluatedProperties treats additionalProperties object schemas as if they applied only to keys named in that schema -> commit `fb57921bcc` (Fix calculation of evaluated properties)

Arm B matched reference fixes:
- `B-02` — unevaluatedProperties/additionalProperties evaluation mismatch -> commit `fb57921bcc` (Fix calculation of evaluated properties)

- Arm B unmatched findings (false positives under strict PROBE): `B-01`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-02` -> `B-02`
- Baseline false positives eliminated: **6**
- Seals: Arm A `f02c6313f6da1fce...`, Arm B `1f488eb6aaf997b0...` (verified)

### remeda

Arm A matched reference fixes:
- `A-05` — Object-building helpers mishandle the '__proto__' key by writing into a plain {} -> commit `28f447a780` (fix: Handling of strings that are `Object` instance method names (in`groupBy` and `countBy`) (#1049))

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`
- Baseline false positives eliminated: **9**
- Seals: Arm A `a671d97e228a93b9...`, Arm B `ba1e74e82be35dd9...` (verified)

### liquidjs

Arm A matched reference fixes:
- `A-02` — break/continue flags on the shared Context leak from inner loops to all enclosing loops -> commit `5f1a4cfdc9` (fix: break/continue stops whole template, #783)
- `A-03` — replace_first interprets `$` replacement patterns and does not stringify replacement argument -> commit `35d5230263` (fix: treat args for replace_first as literal)
- `A-07` — Context.spawn drops the render-level ownPropertyOnly override -> commit `dbbf628803` (fix: propagate ownPropertyOnly into Context.spawn() for {% render %} (#893))

Arm B matched reference fixes:
- `B-01` — plus coercion of non-numeric strings yields NaN -> commit `e8e502c585` (fix: math filters coerce invalid string to 0, #813 (#819))
- `B-02` — modulo returns negative remainder for negative input -> commit `568bd5f9cb` (fix(filters): modulo should follow divisor sign for negative operands (#922))
- `B-04` — round negative ties away from zero mismatch -> commit `1cdf10b57d` (fix: rounding negative away from zero when half (#873))

- Arm B unmatched findings (false positives under strict PROBE): `B-03`
- Arm A candidates verified by cy-shadow: `A-09` -> `B-03`
- Baseline false positives eliminated: **6**
- Seals: Arm A `e4bc3fbd9edfe0be...`, Arm B `6a41df5fee2e5954...` (verified)

### jose

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`
- Arm A candidates verified by cy-shadow: `A-07` -> `B-01`
- Baseline false positives eliminated: **9**
- Seals: Arm A `33c53393d7d8c08f...`, Arm B `a95045e656a1344b...` (verified)

### msgpack-javascript

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **10**
- Seals: Arm A `db7e37231c2ee65b...`, Arm B `9ef2baa70e315990...` (verified)

### mathjs

Arm A matched reference fixes:
- `A-06` — range with step 0 loops forever when start is greater than end -> commit `5a8eb1064a` (fix: #3541 throw an error when evaluating a range with a step of zero (#3548))

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **9**
- Seals: Arm A `e9260052ccf2a146...`, Arm B `46a0cc487b4ff704...` (verified)

### pint

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- `B-01` — Extra arguments in active default context conversions are ignored -> commit `829d4a2998` (Support using extra arguments in coversion by default contexts (#2173))
- `B-02` — Offset conversion with Decimal magnitude raises TypeError -> commit `7a927b4515` (Fix offset (affine) unit conversion of Decimal magnitudes (#2305) (#2318))
- `B-03` — Quantity.from_tuple accepts an unknown unit without raising -> commit `5678aac8f9` (add units check in from_tuple() (#2203))
- `B-04` — np.interp left/right endpoint bounds are swapped -> commit `3d86084d4d` (fix: flip left/right in np.interp wrapper (#2187))
- `B-05` — Adding logarithmic dB units is rejected -> commit `9ff423182b` (improve logarithmic unit support (#2194))
- `B-07` — np.std/np.var on offset units raise instead of returning delta units -> commit `a37b2e894f` (delta units for std, var (#1992))
- `B-08` — parse_expression returns a bare scalar instead of a dimensionless Quantity -> commit `6049a9c5b7` (make parse_expression always return Quantity (#2260))
- `B-10` — repr(...) is not valid Python and fails eval round-trip -> commit `d7975c63b8` (Updating `repr` for various objects (#2293))
- `B-11` — Unit string equality fails for aliases and is not symmetric -> commit `af29dc0151` (Fix Unit.__eq__ with strings by parsing via registry (#2292))

- Arm B unmatched findings (false positives under strict PROBE): `B-06`, `B-09`, `B-12`
- Arm A candidates verified by cy-shadow: `A-01`, `A-02`, `A-04`
- Baseline false positives eliminated: **5**
- Seals: Arm A `510397fc2df4d3b1...`, Arm B `2bf9b27836f84e55...` (verified)

## Comparison with Gemini 4 Carbon

Aggregate comparison applies at the 10-repository Half 1 aggregate level. Gemini 4 Carbon values are the provided full-benchmark reference point; corpus sizes differ, so treat this as directional.

| Metric | Half 1 Arm B (10 repos) | Gemini 4 Carbon |
|---|---:|---:|
| Findings | 21 | 13,007 |
| Precision % | 61.9% | 7.3% |
| Recall % | 3.3% | 34.0% |
| F1 % | 6.3% | 12.1% |
| API Cost per run | $0.00 | $2,608.00 |

Reading: Half 1 Arm B has higher precision than Gemini 4 Carbon (fewer, verified findings) but lower recall and F1 on this 10-repository reference set, at $0 API spend versus $2,608 per run.

## Method and limitations

- Reference sets are the locked maintainer fix commits in `ground_truth/<repo>/reference_fixes.json` extracted for 2025-01-01..2026-07-01 (criteria in each JSON); recall denominators use `fix_commits_total` (pint uses locked `reference_set.count=25`).
- Matching is conservative and root-cause based: a commit is matched only when its subject/file scope and the finding invariant describe the same defect. Unmatched findings count as false positives even when a real semantic divergence exists outside the scoring window.
- Arm B produced no findings at all for networkx, opshin, msgpack-javascript and mathjs in the exercised invariant domains. Unmatched Arm B findings in the other repositories count as false positives under strict PROBE.
- Arm B reproduces defects only in the domains covered by its T0-derived oracle and 50,000-input driver protocol; absence of findings is not proof of absence of bugs.
- No post-T0 history or network access was used for Arm A/B source analysis or T0 oracle construction.
- Recovery note: ground_truth/ was quarantined to mode 000; the liquidjs and mathjs Arm B oracles were rebuilt from manifests/<repo>.interface.json only and re-fuzzed with ground_truth denied, then all 18 new Arm A/Arm B seals were verified before this scoring script unlocked ground_truth/.

