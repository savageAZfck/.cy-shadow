import { encode, decode, decodeMulti, decodeMultiStream, decodeArrayStream, Encoder } from "./msgpack-javascript/src";
async function collect(it: AsyncIterable<unknown>) { const a: unknown[] = []; for await (const x of it) a.push(x); return a; }
async function* chunks(...cs: Uint8Array[]) { for (const c of cs) yield c; }
(async () => {
  // truncated trailing object in multi stream
  try {
    const got = await collect(decodeMultiStream(chunks(Uint8Array.from([0x01, 0x92, 0xc0]))));
    console.log("multi_stream_incomplete: ACCEPTED", JSON.stringify(got));
  } catch (e: any) { console.log("multi_stream_incomplete rejected:", e.constructor.name, e.message); }
  // sync decodeMulti equivalent should throw
  try {
    console.log("sync decodeMulti incomplete:", JSON.stringify([...decodeMulti(Uint8Array.from([0x01, 0x92, 0xc0]))]));
  } catch (e: any) { console.log("sync decodeMulti incomplete rejected:", e.constructor.name, e.message); }
  // maxArrayLength top-level ignored by decodeArrayStream?
  try {
    const got = await collect(decodeArrayStream(chunks(Uint8Array.from([0x93, 1, 2, 3])), { maxArrayLength: 1 } as any));
    console.log("array_stream_maxArrayLength: ACCEPTED", JSON.stringify(got));
  } catch (e: any) { console.log("array_stream_maxArrayLength rejected:", e.constructor.name, e.message); }
  // encode -> decode for unpaired surrogates short and long
  for (const s of ["\ud800", "a".repeat(60) + "\ud800", "\udc00".repeat(30), "😀\ud800"]) {
    try {
      const d = decode(encode(s));
      console.log("surrogate_roundtrip", s.length, JSON.stringify(s) === JSON.stringify(d) ? "ok" : "MISMATCH");
    } catch (e: any) { console.log("surrogate_throw", e.message); }
  }
  // multiple objects in one chunk decodeMultiStream
  const buf = Uint8Array.from([...encode(1), ...encode("x"), ...encode([2])]);
  console.log("multi_same_chunk", JSON.stringify(await collect(decodeMultiStream(chunks(buf)))));
  // array stream split header exactly at chunk end
  try {
    const got = await collect(decodeArrayStream(chunks(Uint8Array.from([0xdc]), Uint8Array.from([0,2, 1, 2]))));
    console.log("split_array_header", JSON.stringify(got));
  } catch (e: any) { console.log("split_array_header error", e.constructor.name, e.message); }
})();
