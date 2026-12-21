# PROBE 20-Repository Master Scorecard — Arm A vs Arm B

- Generated: 2026-12-21T19:29:33Z
- Scope: All 20 PROBE repositories: 19 new fail-closed runs (9 Half 1 + 10 Half 2) + locked pint v2 import; includes Half 2 results
- Strict PROBE rule: an unmatched finding is a false positive.

## Fail-closed attestation

- All 19 newly frozen repositories (9 Half 1 + 10 Half 2) have SHA-256-sealed `arm_a_baseline.json` and `arm_b_cy_shadow.json`; every seal and every frozen T0 tree manifest verified before scoring.
- No frozen snapshot contains `.git`; Arm A/Arm B ran without network access to repository history and with `ground_truth/` locked/read-denied.
- Every Arm B oracle passed `coyote-apple check` and `coyote-apple revcheck --tol 0` with `max_diff: 0.000000`.
- Every Arm B bundle has >= 50,000 differential inputs, a verified standalone reproducer for every finding, and $0 external API spend.
- `ground_truth/` was mode `000` until this standalone scoring script verified all seals, then ran `chmod -R u+rX ground_truth/` (mode after unlock: `0o500`).
- Locked pint v2 artifacts were SHA-256 verified and imported directly; pint was not re-run.
- Half 2 recovery note: liquidjs/mathjs were recovered in Half 1 with blind oracle rebuilds from manifests; all 10 Half 2 repositories were frozen, audited, fuzzed, and sealed with ground truth locked.

## Aggregate — 20 repositories

| Metric | Arm A (baseline static audit) | Arm B (.cy-shadow oracle + fuzzing) | Delta (B - A) |
|---|---:|---:|---:|
| Findings | 192 | 44 | -148 |
| Matched Reference Bugs | 14 | 17 | +3 |
| Precision % | 7.3% | 38.6% | +31.3 pts |
| Recall % | 0.4% | 0.5% | +0.1 pts |
| F1 % | 0.7% | 0.9% | +0.2 pts |
| Baseline False Positives Eliminated | — | 154 | +154 |
| Wall-Clock Time (s) | 5821.00 | 55.46 | -5765.54 |
| CPU Seconds | n/a (not instrumented) | 56.11 | n/a |
| API Cost | $0.00 | $0.00 | $0.00 |

- Reference fix commits across these repositories: **3682** (new runs: 3657 + pint locked: 25).
- Total differential fuzz inputs in Arm B: **1112000**.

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
| sqlglot | Python | 796 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 207.00 | n/a | $0.00 |
| sqlglot | Python | 796 | B | 5 | 0 | 0.0% | 0.0% | 0.0% | 5 | 9.03 | 8.51 | $0.00 |
| pypdf | Python | 104 | A | 10 | 1 | 10.0% | 1.0% | 1.8% | — | 240.00 | n/a | $0.00 |
| pypdf | Python | 104 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 9 | 0.79 | 0.83 | $0.00 |
| fonttools | Python | 127 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 300.00 | n/a | $0.00 |
| fonttools | Python | 127 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 10 | 0.48 | 0.54 | $0.00 |
| weasyprint | Python | 165 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 420.00 | n/a | $0.00 |
| weasyprint | Python | 165 | B | 0 | 0 | 0.0% | 0.0% | 0.0% | 10 | 0.59 | 0.64 | $0.00 |
| prefect | Python | 641 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 330.00 | n/a | $0.00 |
| prefect | Python | 641 | B | 2 | 0 | 0.0% | 0.0% | 0.0% | 8 | 1.89 | 1.77 | $0.00 |
| hono | TypeScript | 159 | A | 8 | 3 | 37.5% | 1.9% | 3.6% | — | 412.00 | n/a | $0.00 |
| hono | TypeScript | 159 | B | 4 | 3 | 75.0% | 1.9% | 3.7% | 4 | 1.23 | 1.04 | $0.00 |
| echarts | TypeScript | 233 | A | 9 | 1 | 11.1% | 0.4% | 0.8% | — | 486.00 | n/a | $0.00 |
| echarts | TypeScript | 233 | B | 1 | 1 | 100.0% | 0.4% | 0.9% | 8 | 0.87 | 0.93 | $0.00 |
| svelte | JavaScript | 605 | A | 9 | 0 | 0.0% | 0.0% | 0.0% | — | 300.00 | n/a | $0.00 |
| svelte | JavaScript | 605 | B | 3 | 0 | 0.0% | 0.0% | 0.0% | 6 | 1.11 | 0.82 | $0.00 |
| pdf.js | JavaScript | 354 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 260.00 | n/a | $0.00 |
| pdf.js | JavaScript | 354 | B | 4 | 0 | 0.0% | 0.0% | 0.0% | 7 | 1.26 | 1.09 | $0.00 |
| openlayers | JavaScript | 104 | A | 10 | 0 | 0.0% | 0.0% | 0.0% | — | 120.00 | n/a | $0.00 |
| openlayers | JavaScript | 104 | B | 4 | 0 | 0.0% | 0.0% | 0.0% | 6 | 1.47 | 1.40 | $0.00 |
| pint (locked) | Python | 25 | A | 8 | 0 | 0.0% | 0.0% | 0.0% | — | 70.00 | n/a | $0.00 |
| pint (locked) | Python | 25 | B | 12 | 9 | 75.0% | 36.0% | 48.6% | 5 | 25.82 | 25.85 | $0.00 |

Notes:
- Wall-Clock for Arm B is incremental oracle-check + fuzz wall clock from sealed bundles (pint: locked incremental total).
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

### sqlglot

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`, `B-02`, `B-03`, `B-04`, `B-05`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-02` -> `B-02`, `A-04` -> `B-03`, `A-09` -> `B-04`, `A-07` -> `B-05`
- Baseline false positives eliminated: **5**
- Seals: Arm A `5df827c6b5b922e7...`, Arm B `21067cdc416c0ca5...` (verified)

### pypdf

Arm A matched reference fixes:
- `A-01` — parse_iso8824_date raises IndexError on an empty date string -> commit `e1b3b42b04` (BUG: Guard empty input to prevent IndexError (#3448))

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **9**
- Seals: Arm A `02022ad41762e494...`, Arm B `608d5a995251b83f...` (verified)

### fonttools

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **10**
- Seals: Arm A `7d1e2e133ee0c8b3...`, Arm B `ae484be1618f963f...` (verified)

### weasyprint

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings: none.
- Baseline false positives eliminated: **10**
- Seals: Arm A `1cd2a694413c929a...`, Arm B `875a1377072a1ffe...` (verified)

### prefect

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`, `B-02`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-02` -> `B-02`
- Baseline false positives eliminated: **8**
- Seals: Arm A `cb9b41a726bab3ba...`, Arm B `6a464e723bbc45ec...` (verified)

### hono

Arm A matched reference fixes:
- `A-01` — getMimeType appends charset to text types while getExtension requires an exact MIME match without charset -> commit `a192df0844` (fix(mime): specify charset parameter per MIME type instead of mechanical detection (#4912))
- `A-02` — getMimeType performs a case-sensitive lookup although its extension regex accepts uppercase letters -> commit `488ea6ab3e` (fix(utils/mime): Normalize input extension to lowercase before MIME check (#4800))
- `A-07` — getQueryParam optimized lookup can match a '?' inside a query value rather than a parameter boundary -> commit `fa8eef7079` (fix(utils/url): make _getQueryParam search behind question mark (#4507))

Arm B matched reference fixes:
- `B-01` — MIME getExtension(getMimeType(name)) round-trip mismatch -> commit `a192df0844` (fix(mime): specify charset parameter per MIME type instead of mechanical detection (#4912))
- `B-03` — getQueryParam optimized boundary lookup mismatch -> commit `fa8eef7079` (fix(utils/url): make _getQueryParam search behind question mark (#4507))
- `B-04` — IPv6 normalized binary round-trip mismatch -> commit `c78932d745` (fix(utils/ipaddr): render the unspecified address binary as "::" (#4998))

- Arm B unmatched findings (false positives under strict PROBE): `B-02`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-04` -> `B-02`, `A-07` -> `B-03`
- Baseline false positives eliminated: **4**
- Seals: Arm A `9203655f8bc29245...`, Arm B `c92652e5a454131e...` (verified)

### echarts

Arm A matched reference fixes:
- `A-01` — round uses binary toFixed and misrounds decimal half-way values -> commit `9171e10b6b` (fix: change the calculation of precision in round method)

Arm B matched reference fixes:
- `B-01` — round decimal precision mismatch -> commit `9171e10b6b` (fix: change the calculation of precision in round method)

- Arm B unmatched findings: none.
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`
- Baseline false positives eliminated: **8**
- Seals: Arm A `309f4b700222c6f7...`, Arm B `b625ac435acc2149...` (verified)

### svelte

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`, `B-02`, `B-03`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-06` -> `B-03`, `A-07` -> `B-02`
- Baseline false positives eliminated: **6**
- Seals: Arm A `7c27a055295a1932...`, Arm B `6b7e84e0893796b2...` (verified)

### pdf.js

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`, `B-02`, `B-03`, `B-04`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-02`, `A-02` -> `B-01`, `A-10` -> `B-04`
- Baseline false positives eliminated: **7**
- Seals: Arm A `234caadcb1ddd9b4...`, Arm B `c692258715d51516...` (verified)

### openlayers

Arm A matched reference fixes:
- None (all Arm A candidates unmatched; strict PROBE false positives).

Arm B matched reference fixes:
- None.

- Arm B unmatched findings (false positives under strict PROBE): `B-01`, `B-02`, `B-03`, `B-04`
- Arm A candidates verified by cy-shadow: `A-01` -> `B-01`, `A-02` -> `B-02`, `A-04` -> `B-03`, `A-06` -> `B-04`
- Baseline false positives eliminated: **6**
- Seals: Arm A `32416fa64793367e...`, Arm B `be85641827650874...` (verified)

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

Aggregate comparison is directional; the benchmark corpus sizes and reference-fix extraction differ. Gemini 4 Carbon values are the provided PROBE leaderboard reference point.

| Metric | Arm B (this scorecard) | Gemini 4 Carbon |
|---|---:|---:|
| Findings | 44 | 13,007 |
| Precision % | 38.6% | 7.3% |
| Recall % | 0.5% | 34.0% |
| F1 % | 0.9% | 12.1% |
| API Cost per run | $0.00 | $2,608.00 |

## Method and limitations

- Reference sets are locked maintainer fix commits in `ground_truth/<repo>/reference_fixes.json` for 2025-01-01..2026-07-01 (fix-subject heuristic, non-test source files); denominator is `fix_commits_total` per repo (pint locked count = 25).
- Matching is conservative and root-cause based: a commit is matched only when its subject/file scope and the finding invariant describe the same defect. Unmatched findings count as false positives even when they are real semantic divergences outside the reference set.
- Arm B exercises T0-derived public-API invariant domains via a 7-field differential driver and 50,000 structured/metamorphic inputs per repository; absence of findings is not proof of absence of bugs.
- No post-T0 history or network access was used for Arm A/B source analysis or T0 oracle construction.
