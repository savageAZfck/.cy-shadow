# .cy-shadow

`cy-shadow` extracts the public API surface of a frozen `pint` snapshot and checks a `coyote-apple` kernel oracle against it with differential fuzzing.

This repository contains the full-surface expansion for the frozen T0 `pint` snapshot and the Arm A vs. Arm B v2 ablation results.

## Layout

- `src/pint_shadow.cy` — `coyote-apple` oracle covering dimensions, affine units, logarithmic units, formatting, contexts, and NumPy helpers.
- `tools/cy_shadow_extract.rs` — extracts public API entries, units, contexts, and signatures from the frozen `pint` source.
- `tools/cy_shadow_fuzz.rs` — differential fuzzer that drives the frozen `pint` driver and compares results with the oracle.
- `tools/pint_legacy_driver.py` — 17-field driver for the frozen `pint` snapshot.
- `tools/arm_a_replay.py` — replays the frozen Arm A baseline.
- `manifest.json` — schema v3 manifest with 50 units, 7 contexts, and 343 API-surface entries.
- `probe_eval/` — frozen Arm A baseline, Arm B v2 findings, reference fixes, and scoring artifacts.

## Checks

```bash
coyote-apple check src/pint_shadow.cy
coyote-apple revcheck src/pint_shadow.cy --tol 0 --json
```

## Build and run

```bash
cargo build --release --bin cy-shadow-extract --bin cy-shadow-fuzz
./target/release/cy-shadow-extract /tmp/cy_shadow_frozen/pint manifest.json
./target/release/cy-shadow-fuzz manifest.json src/pint_shadow.cy tools/pint_legacy_driver.py probe_eval/pint_arm_a_baseline.json probe_eval/pint_arm_b_cy_shadow_v2.json probe_eval/pint_arm_b_cy_shadow_v2.md
```

The v2 run produced 12 unique findings from 162,000 inputs. It matched 9 of 25 post-T0 maintainer fixes: precision 0.750, recall 0.360, F1 0.486. See `probe_eval/pint_ablation_scoring_v2.md`.
