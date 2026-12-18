# PROBE local trial results

## Snapshots
- jsonschema: 1835a08f612ac37c4c0621f09f9b06a67065b52d (2024-12-28, before 2025-01-01)
- msgpack-javascript: 12046e78bd4100c66d03b10a6523e004df60bc6c (2024-08-16, latest before 2025-01-01)

Findings were frozen in `findings.md` before inspecting any commits after the snapshots.

## Findings and matching
Total findings: 11 (jsonschema 3, msgpack-javascript 8).

Matched findings: 1.
- jsonschema finding 1 (`additionalProperties` with an object schema plus `unevaluatedProperties: false`) matches two maintainer fixes in the window:
  - `fb57921` (2025-04-29) Fix calculation of evaluated properties (2020-12)
  - `fc9fe6d` (2026-05-03) Fix unevaluatedProperties under draft 2019-09 with a non-bool adjacent additionalProperties

Unmatched findings: 10.
- jsonschema: `multipleOf` decimal precision false rejection; boolean `items` plus `additionalItems` TypeError.
- msgpack-javascript: 8 stream/encoding findings (trailing bytes, truncated arrays/objects, split array header, `maxArrayLength`, BigInt64 overflow wrapping, invalid Date, lone surrogates).

One additional candidate (`dependentSchemas` with `unevaluatedProperties`) was discarded during verification because the snapshot test suite showed the expected result was wrong.

## Reference set reconstruction
Official PROBE dataset is gated on Hugging Face (`LogicStar/probe` returns auth error). Reference bugs were reconstructed from maintainer fix commits between 2025-01-01 and 2026-07-01.

jsonschema: 6 reference bugs reconstructed from fix commits:
- `51506b9` hostname format handling for `""` and `"."`
- `fb57921` evaluated properties with `additionalProperties` (2020-12)
- `9a957d7` JSON path escaping
- `a916d8f` Validator protocol init signature
- `fc9fe6d` evaluated properties with `additionalProperties` (2019-09)
- one of the remaining in-window fixes (`1cab18f` import-time urllib or `4f8361f` uniqueItems hashing); exact official classification is not public

msgpack-javascript: 3 reference bugs reconstructed:
- `3b62145` built-in extension encoder/decoder index
- `70c21a9` re-entrant `encode()` / `decode()`
- `72c8490` prototype pollution protection for `constructor` / `prototype` keys

## Scores (local approximation)
- Findings: 11
- Matched findings: 1
- Precision: 1/11 = 9.1%
- Reference bugs matched: 2/9 = 22.2% if the two unevaluatedProperties fixes count separately; 1/9 = 11.1% conservative
- F1: 12.9% generous; 10.0% conservative
- jsonschema: precision 1/3 = 33.3%; recall 2/6 = 33.3% generous, 1/6 = 16.7% conservative; F1 33.3% / 22.2%
- msgpack-javascript: precision 0/8 = 0%; recall 0/3 = 0%; F1 0%

## Time and compute
- Wall clock from snapshot setup (09:50:42) to frozen findings (09:59:36): about 9 minutes. Including scoring through 10:01:50: about 11 minutes.
- jsonschema audit harness: 0.68 s real, 0.64 s CPU.
- msgpack audit harnesses: 0.23 s + 0.08 s real, 0.24 s CPU total.
- Existing jsonschema test suite: 2.42 s real, 2.36 s CPU; 7,255 tests pass, 496 skipped.
- Local verification compute: under 4 seconds CPU total.
- No external API calls from the audit harnesses. No metered token/API bill is available for the agent session in this environment.

## Caveats
- Two-repo sample, not a full leaderboard submission.
- Unmatched findings count as false positives under PROBE scoring even if they are real defects. Most unmatched findings were reproduced and checked against docs/spec, but they were not fixed by maintainers in the window.
- Official matcher and reference set may classify findings differently.
