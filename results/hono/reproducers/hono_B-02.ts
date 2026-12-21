#!/Applications/Freebuff.app/Contents/Resources/bun/bun
import * as urlUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/url.ts";
import * as ipUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/ipaddr.ts";
import * as cookieUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/cookie.ts";
import * as mimeUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/utils/mime.ts";
import * as acceptsUtil from "/Users/adamclark/bad_apple/.cy-shadow/frozen/hono/src/helper/accepts/accepts.ts";
const norm = (x, m) => Math.abs(x) % m;
const logic = function logic(op, a, b, c, d, e, f) {
  try {
    if (op === 0) {
      const ext = ["html", "css", "js", "json", "png", "svg", "wasm", "pdf", "txt", "bogus"][norm(a, 10)], mime = mimeUtil.getMimeType("file." + ext), back = mimeUtil.getExtension(mime);
      return ["ok", String(back)];
    }
    if (op === 1) {
      const HEADERS = [
        "text/html; q=0.8, application/json; q=0.5",
        "text/html;q=0.8, application/json;q=0.5",
        "application/json; q=0.2, text/html; q=0.9",
        "text/css; q=0.0, image/png; q=0.4"
      ];
      return ["ok", acceptsUtil.parseAccept(HEADERS[norm(a, 4)]).map((x) => Math.round(x.q * 100)).join(",")];
    }
    if (op === 2) {
      const cs = [
        ["http://x/?foo=?bar&bar=1", "bar"],
        ["http://x/?a=1&b=2", "b"],
        ["http://x/?a=1&a=2", "a"],
        ["http://x/?k&other=1", "k"]
      ][norm(a, 4)], r = urlUtil.getQueryParam(cs[0], cs[1]);
      return ["ok", r === void 0 ? "undefined" : String(r)];
    }
    if (op === 3) {
      const oct = [norm(a, 256), norm(b, 256), norm(c, 256), norm(d, 256)].join(".");
      return ["ok", ipUtil.convertIPv4BinaryToString(ipUtil.convertIPv4ToBinary(oct))];
    }
    if (op === 4) {
      const addr = [
        "::1",
        "1::",
        "2001:db8::1",
        "2001:db8:0:0:0:0:2:1",
        "::ffff:127.0.0.1",
        "fe80::",
        "0:0:0:0:0:0:0:0",
        "2001:2::"
      ][norm(a, 8)];
      return ["ok", ipUtil.convertIPv6BinaryToString(ipUtil.convertIPv6ToBinary(addr))];
    }
    if (op === 5) {
      const CKS = ["a=1; b=2", "x=hello; y=ok", "bad name=1; good=2", 'q="quoted"; r=plain'], p = cookieUtil.parse(CKS[norm(a, 4)]);
      return ["ok", ["a", "b", "x", "y", "good", "q", "r"].map((k) => k + "=" + (p[k] ?? "")).join(",")];
    }
    return ["err:ValueError", ""];
  } catch (err) {
    return ["err:" + err.name, ""];
  }
};
const fields = [1,0,0,0,0,0,0];
const r = logic(...fields);
const expected = ["ok", "80,50"];
console.log("LEGACY:", r[0], r[1]);
console.log("EXPECTED:", expected[0], expected[1]);
if (r[0] !== expected[0] || r[1] !== expected[1]) {
  console.log("REPRODUCED");
  process.exit(0);
}
process.exit(1);
