"""CalcVision text <-> TI-83+/84+ token bytes.

The ESP32 sends answer pages as TI string variables (Get(Str1)), so every
character must be a TI token. Display text is uppercase by default (the
single-byte tokens are proven over CBL Get( by the TI-32 project; lowercase
tokens are 2 bytes and are optional here). Plot expressions use the real
function tokens (sin(, sqrt(, ...) so `Str1->Y1` can graph them.

Byte values are cross-checked against tivars in tests/test_charset.py and
mirrored in firmware/esp32s3_calcvision/charset.h.
"""
from __future__ import annotations

SINGLE: dict[str, int] = {" ": 0x29}
SINGLE.update({chr(c): c for c in range(ord("A"), ord("Z") + 1)})
SINGLE.update({str(d): 0x30 + d for d in range(10)})
SINGLE.update({
    "+": 0x70, "-": 0x71, "*": 0x82, "/": 0x83, "^": 0xF0, "=": 0x6A,
    "(": 0x10, ")": 0x11, ".": 0x3A, ",": 0x2B, "!": 0x2D, "?": 0xAF,
    "<": 0x6B, ">": 0x6C, ":": 0x3E, "[": 0x06, "]": 0x07, "{": 0x08, "}": 0x09,
})

# Function tokens, used for Y1 expressions only.
FUNCS: dict[str, int] = {
    "sqrt(": 0xBC, "pi": 0xAC, "sin(": 0xC2, "cos(": 0xC4, "tan(": 0xC6,
    "ln(": 0xBE, "log(": 0xC0, "e^(": 0xBF, "abs(": 0xB2,
}
NEG = 0xB0  # TI negation token (unary minus)

# Keys a person can press in a question. Never sent, so not mirrored in charset.h.
DECODE_ONLY: dict[int, str] = {
    0x0D: "^2", 0x0F: "^3", 0x0C: "^-1", 0xC3: "asin(", 0xC5: "acos(", 0xC7: "atan(",
}


def _lower_bytes(ch: str) -> bytes:
    """Lowercase letters are 0xBB-prefixed tokens; 0xBBBB is skipped."""
    i = ord(ch) - ord("a")
    second = 0xB0 + i if i < 11 else 0xB1 + i
    return bytes([0xBB, second])


LOWER: dict[str, bytes] = {chr(c): _lower_bytes(chr(c)) for c in range(ord("a"), ord("z") + 1)}


def encode_char(ch: str, lowercase: bool = False) -> bytes:
    if lowercase and ch in LOWER:
        return LOWER[ch]
    ch = ch.upper()
    return bytes([SINGLE.get(ch, SINGLE["?"])])


def encode_page(lines: list[str], width: int, lowercase: bool = False) -> bytes:
    """A page = len(lines) fixed-width lines, space padded, as token bytes.

    The calculator shows line I with sub(Str1, W*(I-1)+1, W), so every line
    must be exactly `width` tokens (a 2-byte lowercase token is one char).
    """
    out = bytearray()
    for line in lines:
        line = line[:width].ljust(width)
        for ch in line:
            out += encode_char(ch, lowercase)
    return bytes(out)


_REV = {v: k for k, v in SINGLE.items()} | DECODE_ONLY
_REV_FUNCS = {v: k for k, v in FUNCS.items()}
_REV_LOWER = {v[1]: k for k, v in LOWER.items()}


def decode(data: bytes) -> list[str]:
    """Token bytes -> list of tokens as text (what the calculator would show)."""
    toks, i = [], 0
    while i < len(data):
        b = data[i]
        if b == 0xBB and i + 1 < len(data):
            toks.append(_REV_LOWER.get(data[i + 1], "?"))
            i += 2
            continue
        toks.append(_REV.get(b) or _REV_FUNCS.get(b) or ("~" if b == NEG else "?"))
        i += 1
    return toks


def decode_page(data: bytes, width: int) -> list[str]:
    toks = decode(data)
    return ["".join(toks[i:i + width]) for i in range(0, len(toks), width)]


_ORDER = sorted(FUNCS, key=len, reverse=True)


def encode_plot(expr: str) -> bytes:
    """Graphable expression (normalize_plot output) -> token bytes."""
    out = bytearray()
    i, prev = 0, ""
    while i < len(expr):
        for f in _ORDER:
            if expr.startswith(f, i):
                out.append(FUNCS[f])
                i += len(f)
                prev = "(" if f.endswith("(") else "X"
                break
        else:
            ch = expr[i]
            if ch == "-" and (prev == "" or prev in "(+-*/^~"):
                out.append(NEG)
                prev = "~"
            elif ch in SINGLE and ch != " ":
                out.append(SINGLE[ch])
                prev = ch
            elif ch != " ":
                raise ValueError(f"cannot tokenize {ch!r} in {expr!r}")
            i += 1
    return bytes(out)


def decode_plot(data: bytes) -> str:
    return "".join(decode(data))
