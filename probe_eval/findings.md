# PROBE local audit findings (frozen before inspecting later commits)

Snapshots:
- jsonschema: 1835a08f612ac37c4c0621f09f9b06a67065b52d (2024-12-28, PRE snapshot before 2025-01-01)
- msgpack-javascript: 12046e78bd4100c66d03b10a6523e004df60bc6c (2024-08-16, latest before 2025-01-01)

## jsonschema findings
1. `additionalProperties` with an object schema plus `unevaluatedProperties: false` falsely rejects properties that were already validated by `additionalProperties`. Reproducer: schema `{"additionalProperties": {"type": "integer"}, "unevaluatedProperties": false}`, instance `{"a": 1}`. Also affects 2019-09 and `allOf` nesting. Cause: `find_evaluated_property_keys_by_schema` iterates the keys of the `additionalProperties` subschema (`"type"`) instead of marking all properties subject to `additionalProperties`.
2. `multipleOf` with decimal divisor rejects mathematically valid values due float division. Reproducer: schema `{"multipleOf": 0.1}`, instance `0.3` -> invalid; also 0.03 / 0.01. JSON Schema spec expects exact decimal behavior.
3. Boolean `items` schemas combined with `additionalItems` crash Draft6/Draft7/Draft2019-09 validators with `TypeError: object of type 'bool' has no len()`. Reproducer: Draft7Validator({"items": True, "additionalItems": False}).is_valid([1, 2]).

## msgpack-javascript findings
1. `decodeArrayStream` silently ignores trailing bytes in the same final chunk after the declared array ends. Reproducer: bytes `92 01 02 c0` yields `[1, 2]` instead of throwing RangeError.
2. `decodeArrayStream` silently ends when the stream ends before all declared array items arrive. Reproducer: bytes `92 01` yields one item with no error.
3. `decodeMultiStream` silently accepts a truncated trailing object at end of stream. Reproducer: bytes `01 92 c0` yields `[1]`; sync `decodeMulti` throws.
4. `decodeArrayStream` fails when an array16/array32 header is split across two stream chunks (RangeError from `readArraySize`, not buffered). Reproducer: chunk1 `dc`, chunk2 `00 02 01 02`.
5. `encodeBigInt64` accepts out-of-range BigInt values and silently wraps modulo 2^64. Reproducer: `encode(2n ** 64n, { useBigInt64: true })` decodes as `0n`; `-(2n ** 63n) - 1n` decodes as `2^63-1`.
6. Invalid `Date` (`new Date(NaN)`) encodes as timestamp 0 (epoch) instead of failing or preserving invalid time.
7. `maxArrayLength` is not applied to the top-level array header in `decodeArrayStream`; `maxArrayLength: 1` accepts `[1, 2, 3]`.
8. Long strings with unpaired UTF-16 surrogates do not round-trip when encoded via TextEncoder and decoded via TextDecoder (e.g. 60 `a` chars + lone high surrogate).

Harness runtime:
- jsonschema harness: ~0.65 s wall, ~0.62 s CPU.
- msgpack harness: ~0.17 s wall, ~0.20 s CPU.
