import assert from "assert";
import { encode, decode, encodeMulti, decodeMulti, decodeAsync, decodeArrayStream, decodeStream, Encoder, Decoder } from "./msgpack-javascript/src";

async function collect(it: AsyncIterable<unknown>) { const a: unknown[] = []; for await (const x of it) a.push(x); return a; }
async function* chunks(...cs: Uint8Array[]) { for (const c of cs) yield c; }

async function main() {
  const findings: string[] = [];
  // 1. extra bytes in final chunk of decodeArrayStream
  try {
    const stream = chunks(Uint8Array.from([0x92, 0x01, 0x02, 0xc0]));
    const got = await collect(decodeArrayStream(stream));
    findings.push(`array_stream_extra_bytes: accepted trailing 0xc0 after array, got ${JSON.stringify(got)}`);
  } catch (e: any) { console.log("array_stream_extra_bytes properly rejected:", e.constructor.name, e.message); }
  // 1b extra bytes in a separate chunk
  try {
    const got = await collect(decodeArrayStream(chunks(Uint8Array.from([0x92, 0x01, 0x02]), Uint8Array.from([0xc0]))));
    console.log("array_stream_extra_separate_chunk rejected");
  } catch (e: any) { findings.push(`array_stream_extra_second_chunk: rejected with ${e.constructor.name}: ${e.message}`); }
  // 2. incomplete array stream silently ends
  try {
    const got = await collect(decodeArrayStream(chunks(Uint8Array.from([0x92, 0x01]))));
    findings.push(`array_stream_incomplete: silently ended after ${got.length}/2 items, got ${JSON.stringify(got)}`);
  } catch (e: any) { console.log("array_stream_incomplete properly rejected:", e.constructor.name, e.message); }
  // 3. decodeMultiStream incomplete trailing object silently ends
  try {
    const got = await collect(decodeStream(chunks(Uint8Array.from([0x01, 0x92, 0xc0]))));
    findings.push(`multi_stream_incomplete_trailing: silently ended, got ${JSON.stringify(got)}`);
  } catch (e: any) { console.log("multi_stream_incomplete properly rejected:", e.constructor.name, e.message); }
  // 4. bigint range wrap
  for (const big of [2n ** 64n, -(2n ** 63n) - 1n, 2n ** 100n]) {
    try {
      const enc = encode(big, { useBigInt64: true });
      const dec = decode(enc, { useBigInt64: true });
      if (dec !== big) findings.push(`bigint_wrap: ${big} -> encoded ${Buffer.from(enc).toString("hex")} -> decoded ${dec}`);
    } catch (e: any) { console.log("bigint range rejected:", big.toString(), e.constructor.name); }
  }
  // 5. invalid Date
  try {
    const d = new Date(NaN);
    const byte = encode(d);
    const dec = decode(byte) as Date;
    if (!(dec instanceof Date) || !Number.isNaN(dec.getTime())) findings.push(`invalid_date: encoded ${Buffer.from(byte).toString("hex")} -> decoded ${dec}`);
  } catch (e: any) { console.log("invalid Date rejected:", e.constructor.name, e.message); }
  // 6. map key edge cases
  for (const key of ["__proto__", "constructor", "prototype", "toString"]) {
    try {
      const b = encode({ [key]: 1 });
      const d = decode(b) as any;
      const ok = Object.prototype.hasOwnProperty.call(d, key) && d[key] === 1;
      if (!ok) findings.push(`map_key_roundtrip_fail: ${key} -> ${JSON.stringify(d)}`);
    } catch (e: any) { findings.push(`map_key_throw: ${key} -> ${e.constructor.name}: ${e.message}`); }
  }
  // 7. naive roundtrip fuzz
  let seed = 12345;
  const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  function gen(depth: number): any {
    const t = Math.floor(rnd() * (depth > 2 ? 6 : 7));
    switch (t) {
      case 0: return Math.floor(rnd() * 2e9) - 1e9;
      case 1: return (rnd() - 0.5) * 1e9;
      case 2: {
        const chars = ["a", "\u0000", "\u007f", "\u0080", "\u07ff", "\u0800", "\uffff", "😀", "\ud800", "\udc00"];
        let s = ""; const n = Math.floor(rnd() * 80); for (let i = 0; i < n; i++) s += chars[Math.floor(rnd() * chars.length)]; return s;
      }
      case 3: return null;
      case 4: return rnd() < 0.5;
      case 5: return new Date(Math.floor((rnd() - 0.5) * 8e12));
      case 6: if (rnd() < 0.5) { const a = []; const n = Math.floor(rnd() * 8); for (let i = 0; i < n; i++) a.push(gen(depth + 1)); return a; }
        else { const o: any = {}; const n = Math.floor(rnd() * 8); for (let i = 0; i < n; i++) o["k" + Math.floor(rnd() * 100)] = gen(depth + 1); return o; }
      default: return new Uint8Array([1, 2, 3]);
    }
  }
  let fuzz_fail = 0;
  for (let i = 0; i < 3000; i++) {
    const v = gen(0);
    try {
      const enc = encode(v, { sortKeys: rnd() < 0.5 });
      const dec = decode(enc);
      if (v instanceof Date) { if (!(dec instanceof Date) || dec.getTime() !== v.getTime()) throw new Error("date mismatch"); }
      else if (v instanceof Uint8Array) { assert.deepStrictEqual(dec, v); }
      else assert.deepStrictEqual(dec, v);
    } catch (e: any) { fuzz_fail++; if (fuzz_fail < 5) findings.push(`fuzz_roundtrip: ${e.message} on ${JSON.stringify(v)}`); }
  }
  console.log("FUZZ_FAILS", fuzz_fail);
  console.log("FINDINGS");
  for (const f of findings) console.log(f);
}
main().catch(e => { console.error(e); process.exit(1); });
