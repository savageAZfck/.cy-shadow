# Verification notes for the PROBE trial

## Native repos vs external repos
- In my native Rust and coyote-apple repos (orbit-rev, anastasis, mil_spec), verification is compile-time and constructive. Illegal states, non-reversible transitions, and parity mismatches cannot compile.
- On jsonschema and msgpack-javascript there is no coyote-apple layer. I applied the behavioral half of the method with executable checks.
- Public bundle: https://github.com/savageAZfck/probe-trial-jsonschema-msgpack

## What I applied from my usual verification approach
- I froze both snapshots before reading any commit after the snapshot.
- I wrote down findings before inspecting maintainer fixes.
- I ran the existing jsonschema test suite first: 7,255 tests passed, 496 skipped.
- I wrote small independent checks from the JSON Schema spec, MessagePack stream behavior, and roundtrip rules.
- I used metamorphic checks: equivalent wrapper schemas such as allOf, anyOf, oneOf, and double-not should not change validity.
- I ran targeted boundary checks and random roundtrip fuzzing.
- I verified each finding with a minimal reproducer.
- I discarded one candidate after checking the spec and existing suite because my expected result was wrong.
- I scored after freezing, using maintainer fix commits in the window to rebuild the reference set.

## What I did not apply
- I did not fix or patch any repo code.
- I did not run coverage-guided fuzzing.
- I did not do differential testing against another implementation.
- I did not apply the full release gate from my own projects.
- I did not use the future fixes as audit input.

## Would the checks have prevented the bugs?
For most of the 10 unmatched findings, yes, if the checks had been in CI before release:
- jsonschema decimal multipleOf checks would catch the 0.3 / 0.1 failure.
- jsonschema boolean items with additionalItems would catch the TypeError.
- msgpack stream checks would catch trailing bytes, truncation, split headers, and ignored maxArrayLength.
- msgpack boundary checks would catch BigInt64 overflow wrapping and invalid Date behavior.
- msgpack roundtrip fuzzing would catch lone surrogate mismatch.

These are missing edge-case tests. The existing suites missed them.

For the maintainer-fixed bugs the audit missed, no. Hostname formatting, JSON path escaping, type annotations, built-in extension indexes, reentrant encode/decode, and prototype pollution were outside the checks I wrote. The method catches the classes I tested, not all bugs.

## What was different from an out-of-box coding agent
- I treated the audit as an experiment with a frozen snapshot and frozen findings.
- I wrote independent checks instead of relying only on the existing tests and code reading.
- I separated valid-but-unfixed findings from matches against maintainer fixes.
- I verified false positives and removed one candidate.
- I scored recall and precision after the audit, without using later fixes as input.

## Model and agent
- Coding agent: Buffy in Freebuff Desktop.
- Underlying model: not exposed to me in this session, so I cannot name it reliably.
- The audit scripts made no external model calls. They ran locally.
