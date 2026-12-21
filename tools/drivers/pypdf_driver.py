#!/usr/bin/env python3
"""Arm B legacy driver for frozen pypdf T0 utility and generic-object contracts."""
import inspect
import json
import os
import stat
import sys
sys.dont_write_bytecode = True

FROZEN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frozen", "pypdf"))
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)

from io import BytesIO  # noqa: E402
from pypdf._utils import (  # noqa: E402
    _get_max_pdf_version_header,
    check_if_whitespace_only,
)
from pypdf.filters import ASCIIHexDecode  # noqa: E402
from pypdf.generic._rectangle import RectangleObject  # noqa: E402
from pypdf.generic._utils import hex_to_rgb  # noqa: E402


def case(fields):
    op, a, b, c, d, e, f = fields
    norm = lambda x, m: abs(int(x)) % m
    HEADERS = [
        "%PDF-1.3", "%PDF-1.4", "%PDF-1.5", "%PDF-1.6",
        "%PDF-1.7", "%PDF-2.0", "%PDF-9.9",
    ]
    WS_TABLE = [
        b"", b" ", b" \n\r\t\x00", b"a", b" a", b"\x0b",
        b"\x0c", b"%", b">", b"\x00", b"\t\n", b"1",
    ]
    HEX_TABLE = [
        "#FF00AA", "00ff10", "#123456", "abc", "#000000",
        "FFFFFF", "#gggggg", "", "#12345678", "ABCDEF",
    ]
    AHX_TABLE = [
        b"48656c6c6f>", b"4 8 6 5>", b"F>", b"GG>", b"abc>",
        b"41 42 43>", b">", b"00ff>", b"1>", b"zz>",
    ]
    try:
        if op == 0:
            left = norm(a, 41) - 20
            bottom = norm(b, 41) - 20
            right = left + norm(c, 15)
            top = bottom + norm(d, 15)
            rect = RectangleObject((left, bottom, right, top))
            return "ok", "S:%d:%d:E" % (int(round(float(rect.width))), int(round(float(rect.height))))
        if op == 1:
            left = norm(a, 31) - 15
            bottom = norm(b, 31) - 15
            right = left + norm(c, 11)
            top = bottom + norm(d, 11)
            sx = norm(e, 7) - 3
            sy = norm(f, 7) - 3
            rect = RectangleObject((left, bottom, right, top)).scale(sx, sy)
            return "ok", "S:%d:%d:%d:%d:E" % (
                int(round(float(rect.left))), int(round(float(rect.bottom))),
                int(round(float(rect.right))), int(round(float(rect.top))),
            )
        if op == 2:
            h1 = HEADERS[norm(a, 7)]
            h2 = HEADERS[norm(b, 7)]
            return "ok", "S:" + _get_max_pdf_version_header(h1, h2) + ":E"
        if op == 3:
            value = WS_TABLE[norm(a, 12)]
            return "ok", "1" if check_if_whitespace_only(value) else "0"
        if op == 4:
            value = HEX_TABLE[norm(a, 10)]
            r, g, bl = hex_to_rgb(value)
            return "ok", "S:%d:%d:%d:E" % (
                int(round(r * 255)), int(round(g * 255)), int(round(bl * 255)),
            )
        if op == 5:
            data = AHX_TABLE[norm(a, 10)]
            decoded = ASCIIHexDecode.decode(data)
            return "ok", "S:" + decoded.hex() + ":E"
        return "err:ValueError", ""
    except Exception as exc:
        return "err:" + type(exc).__name__, ""


BOUNDARY = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, 8, 9, 11, 13, 17, 19, 23, 29, 31, 37]


def generate(n, out_path, manifest_path):
    state = 0x5EED1234

    def nxt():
        nonlocal state
        x = state
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        state = x & 0xFFFFFFFF
        return state

    lines = []
    for i in range(n):
        op = i % 6
        vals = []
        for _ in range(6):
            r = nxt()
            v = BOUNDARY[(r >> 8) % len(BOUNDARY)] if r % 100 < 70 else int((r >> 12) % 101) - 50
            vals.append(v)
        # make table selectors cycle densely while keeping value inputs varied
        vals[0] = (i // 6) % 17 - 8
        if op in (2, 3, 4, 5):
            vals[0] = i % 13
        lines.append(",".join([str(op)] + [str(v) for v in vals]))
    with open(out_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def run(manifest_path, inputs_path, outputs_path):
    lines = [ln.strip() for ln in open(inputs_path) if ln.strip()]
    out = []
    for idx, line in enumerate(lines):
        fields = [int(x) for x in line.split(",")]
        status, payload = case(fields)
        out.append(f"L {idx} {status} {payload}")
    with open(outputs_path, "w") as fh:
        fh.write("\n".join(out) + ("\n" if out else ""))


TITLES = {
    0: "RectangleObject width/height mismatch",
    1: "RectangleObject.scale coordinate mismatch",
    2: "PDF header version selection mismatch",
    3: "check_if_whitespace_only classification mismatch",
    4: "hex_to_rgb channel conversion mismatch",
    5: "ASCIIHexDecode odd-length/decoding mismatch",
}
INVARIANTS = {
    0: "RectangleObject width and height are right-left and top-bottom.",
    1: "RectangleObject.scale multiplies each of left, bottom, right, top by the matching scale factor.",
    2: "_get_max_pdf_version_header returns the higher valid PDF version, or raises ValueError when neither header is valid.",
    3: "check_if_whitespace_only is True exactly when every byte is one of PDF whitespace space/LF/CR/TAB/NUL.",
    4: "hex_to_rgb converts six hex digits into three channels each in [0, 1].",
    5: "ASCIIHexDecode decodes pairs of hex digits, skips whitespace, stops at EOD, and never leaks AssertionError for odd trailing data.",
}


def describe(manifest_path, line, out_path):
    op = int(line.split(",")[0])
    with open(out_path, "w") as fh:
        json.dump({
            "title": TITLES.get(op, "pypdf divergence"),
            "violated_invariant": INVARIANTS.get(op, "pypdf utility result must match its contract."),
        }, fh)


def repro(manifest_path, line, out_path, oracle_status, oracle_payload):
    fields = [int(x) for x in line.split(",")]
    src = inspect.getsource(case)
    code = f'''#!{sys.executable}
import sys
sys.dont_write_bytecode = True
FROZEN = {FROZEN!r}
if FROZEN not in sys.path:
    sys.path.insert(0, FROZEN)
from io import BytesIO
from pypdf._utils import _get_max_pdf_version_header, check_if_whitespace_only
from pypdf.filters import ASCIIHexDecode
from pypdf.generic._rectangle import RectangleObject
from pypdf.generic._utils import hex_to_rgb

{src}
fields = {fields!r}
status, payload = case(fields)
expected = ({oracle_status!r}, {oracle_payload!r})
print("LEGACY:", status, payload)
print("EXPECTED:", expected[0], expected[1])
if (status, payload) != expected:
    print("REPRODUCED")
    raise SystemExit(0)
raise SystemExit(1)
'''
    with open(out_path, "w") as fh:
        fh.write(code)
    os.chmod(out_path, 0o755)


def main():
    cmd = sys.argv[1]
    if cmd == "generate":
        generate(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "describe":
        describe(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "repro":
        repro(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else "")
    else:
        raise SystemExit("unknown command " + cmd)


if __name__ == "__main__":
    main()
