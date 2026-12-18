# PROBE local trial bundle

This folder contains the harness, frozen findings, scoring, and verification notes for the two-repo PROBE trial.

## Files
- `findings.md` - findings frozen before reading commits after the snapshots.
- `results.md` - reconstructed reference set, scores, time, compute, and caveats.
- `verification_notes.md` - what the verification approach covered and missed.
- `audit_jsonschema.py` - targeted checks and metamorphic fuzzing for jsonschema.
- `audit_msgpack.ts` - targeted checks and roundtrip fuzzing for msgpack-javascript.
- `audit_msgpack2.ts` - extra stream and surrogate checks for msgpack-javascript.
- `findings_jsonschema.txt` - raw jsonschema harness output.
- `findings_msgpack.txt` - raw msgpack harness output.
- `probe_trial_harness_and_findings.zip` - zip of the files above.

## Snapshots
- jsonschema: `1835a08f612ac37c4c0621f09f9b06a67065b52d` (2024-12-28)
- msgpack-javascript: `12046e78bd4100c66d03b10a6523e004df60bc6c` (2024-08-16)

## Reproduce
Expected layout:
```text
/tmp/probe_trial/
  jsonschema/
  msgpack-javascript/
  audit_jsonschema.py
  audit_msgpack.ts
  audit_msgpack2.ts
```

Clone and freeze:
```bash
mkdir -p /tmp/probe_trial
git clone https://github.com/python-jsonschema/jsonschema /tmp/probe_trial/jsonschema
git -C /tmp/probe_trial/jsonschema checkout 1835a08f612ac37c4c0621f09f9b06a67065b52d
git clone https://github.com/msgpack/msgpack-javascript /tmp/probe_trial/msgpack-javascript
git -C /tmp/probe_trial/msgpack-javascript checkout 12046e78bd4100c66d03b10a6523e004df60bc6c
```

Python dependencies:
```bash
python3 -m pip install -t /tmp/probe_deps referencing attrs rpds-py jsonschema-specifications
```

Node dependencies:
```bash
# Node v26.15.1 was used. Any recent Node with tsx should work.
cd /tmp/probe_trial/msgpack-javascript
npm install
npm install --no-save typescript@5.5.4 tsx@4
```

Run:
```bash
PYTHONPATH=/tmp/probe_deps:/tmp/probe_trial/jsonschema python3 /tmp/probe_trial/audit_jsonschema.py

cd /tmp/probe_trial/msgpack-javascript
PATH=/tmp/node/bin:$PATH ./node_modules/.bin/tsx /tmp/probe_trial/audit_msgpack.ts
PATH=/tmp/node/bin:$PATH ./node_modules/.bin/tsx /tmp/probe_trial/audit_msgpack2.ts
```

Existing jsonschema suite:
```bash
PYTHONPATH=/tmp/probe_deps:/tmp/probe_trial/jsonschema python3 -m unittest jsonschema.tests.test_jsonschema_test_suite
```

## Notes
- The msgpack harness imports `./msgpack-javascript/src` relative to the script location, so keep the scripts in `/tmp/probe_trial` beside the cloned repos.
- The official PROBE dataset is gated on Hugging Face. The reference set in `results.md` was reconstructed from maintainer fix commits between Jan 1 2025 and Jul 1 2026.
- Unmatched findings count as false positives under PROBE scoring even when they are real defects.
