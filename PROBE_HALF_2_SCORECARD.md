# PROBE Half 2 Scorecard — Arm A vs Arm B

- Generated: 2026-12-21T19:29:33Z
- Scope: 10 Half 2 repositories (5 Python, 2 TypeScript, 3 JavaScript); 9 Half 1 + locked pint are combined in the master 20-repository scorecard
- Strict PROBE rule: an unmatched finding is a false positive.

## Fail-closed attestation

- All 19 newly frozen repositories (9 Half 1 + 10 Half 2) have SHA-256-sealed `arm_a_baseline.json` and `arm_b_cy_shadow.json`; every seal and every frozen T0 tree manifest verified before scoring.
- No frozen snapshot contains `.git`; Arm A/Arm B ran without network access to repository history and with `ground_truth/` locked/read-denied.
- Every Arm B oracle passed `coyote-apple check` and `coyote-apple revcheck --tol 0` with `max_diff: 0.000000`.
- Every Arm B bundle has >= 50,000 differential inputs, a verified standalone reproducer for every finding, and $0 external API spend.
- `ground_truth/` was mode `000` until this standalone scoring script verified all seals, then ran `chmod -R u+rX ground_truth/` (mode after unlock: `0o500`).
- Locked pint v2 artifacts were SHA-256 verified and imported directly; pint was not re-run.
- Half 2 recovery note: liquidjs/mathjs were recovered in Half 1 with blind oracle rebuilds from manifests; all 10 Half 2 repositories were frozen, audited, fuzzed, and sealed with ground truth locked.

## Aggregate — 10 repositories

| Metric | Arm A (baseline static audit) | Arm B (.cy-shadow oracle + fuzzing) | Delta (B - A) |
|---|---:|---:|---:|
| Findings | 96 | 23 | -73 |
| Matched Reference Bugs | 5 | 4 | -1 |
| Precision % | 5.2% | 17.4% | +12.2 pts |
| Recall % | 0.2% | 0.1% | -0.0 pts |
| F1 % | 0.3% | 0.2% | -0.1 pts |
| Baseline False Positives Eliminated | — | 73 | +73 |
| Wall-Clock Time (s) | 3075.00 | 18.70 | -3056.30 |
| CPU Seconds | n/a (not instrumented) | 17.57 | n/a |
| API Cost | $0.00 | $0.00 | $0.00 |

- Reference fix commits across these repositories: **3288** (new runs: 3288).
- Total differential fuzz inputs in Arm B: **500000**.

## Per-repository scorecard

| Repository | Language | Ref fixes | Arm | Findings | Matched Ref Bugs | Precision % | Recall % | F1 % | Baseline FP Eliminated | Wall-Clock (s) | CPU (s) | API Cost |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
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

Notes:
- Wall-Clock for Arm B is incremental oracle-check + fuzz wall clock from sealed bundles (pint: locked incremental total).
- Arm A CPU was not instrumented, same as the locked pint baseline.
- Baseline False Positives Eliminated = Arm A candidates neither matched to a reference fix nor verified by an Arm B finding (pint value imported from locked v2 delta).

## Matched and unmatched findings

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

## Comparison with Gemini 4 Carbon

Aggregate comparison is directional; the benchmark corpus sizes and reference-fix extraction differ. Gemini 4 Carbon values are the provided PROBE leaderboard reference point.

| Metric | Arm B (this scorecard) | Gemini 4 Carbon |
|---|---:|---:|
| Findings | 23 | 13,007 |
| Precision % | 17.4% | 7.3% |
| Recall % | 0.1% | 34.0% |
| F1 % | 0.2% | 12.1% |
| API Cost per run | $0.00 | $2,608.00 |

## Method and limitations

- Reference sets are locked maintainer fix commits in `ground_truth/<repo>/reference_fixes.json` for 2025-01-01..2026-07-01 (fix-subject heuristic, non-test source files); denominator is `fix_commits_total` per repo (pint locked count = 25).
- Matching is conservative and root-cause based: a commit is matched only when its subject/file scope and the finding invariant describe the same defect. Unmatched findings count as false positives even when they are real semantic divergences outside the reference set.
- Arm B exercises T0-derived public-API invariant domains via a 7-field differential driver and 50,000 structured/metamorphic inputs per repository; absence of findings is not proof of absence of bugs.
- No post-T0 history or network access was used for Arm A/B source analysis or T0 oracle construction.
