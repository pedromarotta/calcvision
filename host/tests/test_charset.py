"""Our token table must match what TI's own tokenizer (via tivars) produces."""
import pytest
from tivars import TIProgram

from calcvision import charset as C


def ti_bytes(src: str) -> bytes:
    p = TIProgram(name="T")
    p.load_string(src)
    return bytes(p.data)


@pytest.mark.parametrize("ch", sorted(set(C.SINGLE) - {" "}))
def test_single_tokens_match_tivars(ch):
    # Inside a string literal: '"' + token + '"'
    assert ti_bytes(f'"{ch}"') == b"\x2a" + bytes([C.SINGLE[ch]]) + b"\x2a"


def test_space_token():
    assert ti_bytes('" "') == b"\x2a\x29\x2a"


@pytest.mark.parametrize("ch", "abcklmnsz")
def test_lowercase_tokens_match_tivars(ch):
    assert ti_bytes(f'"{ch}"') == b"\x2a" + C.LOWER[ch] + b"\x2a"


@pytest.mark.parametrize("name,src", [
    ("sqrt(", "sqrt("), ("pi", "pi"), ("sin(", "sin("), ("cos(", "cos("),
    ("tan(", "tan("), ("ln(", "ln("), ("log(", "log("), ("e^(", "e^^("), ("abs(", "abs("),
])
def test_function_tokens_match_tivars(name, src):
    assert ti_bytes(src) == bytes([C.FUNCS[name]])


def test_negation_token():
    assert ti_bytes("~") == bytes([C.NEG])


def test_decode_only_tokens_match_tivars():
    src = {"^2": "²", "^3": "³", "^-1": "⁻¹", "asin(": "sin⁻¹(", "acos(": "cos⁻¹(", "atan(": "tan⁻¹("}
    assert {t: ti_bytes(src[t]) for t in C.DECODE_ONLY.values()} == {t: bytes([b]) for b, t in C.DECODE_ONLY.items()}
    assert C.decode(bytes(C.DECODE_ONLY)) == list(C.DECODE_ONLY.values())  # one list entry per token


def test_page_roundtrip_fixed_width():
    lines = ["ANS: X=2 OR X=3", "", "Y=(A+B)/2"]
    data = C.encode_page(lines, 22)
    assert len(data) == 22 * 3
    assert [ln.rstrip() for ln in C.decode_page(data, 22)] == lines


def test_page_lowercase_counts_tokens_not_bytes():
    data = C.encode_page(["sin x"], 10, lowercase=True)
    assert len(C.decode(data)) == 10 and len(data) > 10


def test_plot_tokens_graphable():
    data = C.encode_plot("-X^2+3sin(X)-e^(-X)")
    assert data[0] == C.NEG                      # leading unary minus
    assert data.count(bytes([C.SINGLE["-"]])) == 1  # binary minus kept
    assert C.decode_plot(data) == "~X^2+3sin(X)-e^(~X)"


def test_plot_tokenizes_like_ti():
    assert C.encode_plot("X^2-5X+6") == ti_bytes("X^2-5X+6")
    assert C.encode_plot("sin(X)/X") == ti_bytes("sin(X)/X")
