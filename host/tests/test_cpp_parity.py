"""The ESP32 formatter (C++) must produce the same screens as the Python one."""
import shutil
import subprocess
from pathlib import Path

import pytest

from calcvision import formatter as F
from test_formatter import MATH, NASTY

ROOT = Path(__file__).resolve().parents[2]
SRC = [ROOT / "firmware/tests/formatter_cli.cpp", ROOT / "firmware/esp32s3_calcvision/formatter.cpp"]

CASES = NASTY + [raw for raw, _ in MATH] + [
    "ANS: 1\nY1=x**2+1",
    "ANS: 1\nY1=|x-2|",
    "ANS: 1\nY1=1½x",
    "ANS: 1\nY1=x^2 + 2 1/2",
    "1) x^2 - 5x + 6 = 0\n2) Factor: (x-2)(x-3)=0\nANS: x=2 or x=3\nY1=x^2-5x+6",
    "1) u=0, a=9.8 m/s^2, t=3 s\n2) s=ut+(1/2)at^2\nANS: s=44.1 m",
    "Use \\dfrac{1}{2}mv^{2} and \\sqrt{2gh}; v ≈ 4.4 m/s\nY1 = e^(-x)sin(x)",
    "  ## Answer\n\n\n\nANS: 12\nY1=e*x",
]


@pytest.fixture(scope="module")
def cli(tmp_path_factory):
    cxx = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
    if not cxx:
        pytest.skip("no C++ compiler")
    exe = tmp_path_factory.mktemp("cpp") / "fmt"
    subprocess.run([cxx, "-std=c++17", "-O1", "-o", str(exe), *map(str, SRC)], check=True)
    return exe


def run_cpp(exe, raw, width, per):
    out = subprocess.run([str(exe)], input=f"{width}\n{per}\n{raw}".encode(),
                         capture_output=True, check=True).stdout.decode()
    body, plot = out.rsplit("\x1ePLOT:", 1)
    pages = [p.split("\n")[:-1] for p in body.split("\f\n")]
    plot = plot.strip()
    return pages, (None if plot == "-" else plot)


@pytest.mark.parametrize("raw", CASES)
@pytest.mark.parametrize("width", [22, 26])
def test_cpp_matches_python(cli, raw, width):
    assert run_cpp(cli, raw, width, 8) == F.format_answer(raw, width, 8)


@pytest.fixture(scope="module")
def charset_cli(tmp_path_factory):
    cxx = shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
    if not cxx:
        pytest.skip("no C++ compiler")
    exe = tmp_path_factory.mktemp("cpp") / "cs"
    subprocess.run([cxx, "-std=c++17", "-o", str(exe), str(ROOT / "firmware/tests/charset_cli.cpp")], check=True)
    return exe


@pytest.mark.parametrize("raw", CASES)
def test_cpp_page_tokens_match_python(cli, charset_cli, raw):
    from calcvision import charset
    pages, _ = F.format_answer(raw, 22, 8)
    for page in pages:
        out = subprocess.run([str(charset_cli)], input=(f"page 22 {len(page)}\n" + "\n".join(page) + "\n").encode(),
                             capture_output=True, check=True).stdout.decode().strip()
        assert bytes.fromhex(out) == charset.encode_page(page, 22)


@pytest.mark.parametrize("expr", ["X^2-5X+6", "-X^2+3sin(X)-e^(-X)", "sqrt(X)*pi", "abs(X-2)/ln(X)"])
def test_cpp_plot_tokens_match_python(charset_cli, expr):
    from calcvision import charset
    out = subprocess.run([str(charset_cli)], input=f"plot\n{expr}".encode(),
                         capture_output=True, check=True).stdout.decode().strip()
    assert bytes.fromhex(out) == charset.encode_plot(expr)
