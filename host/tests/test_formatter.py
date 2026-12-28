import pytest

from calcvision import formatter as F

NASTY = [
    r"**Step 1:** $\frac{d}{dx}\left(x^{2}\right) = 2x$",
    r"\[ \int_{0}^{3} (2x+1)\,dx = \left[x^2 + x\right]_0^3 = 12 \]",
    "f'(x) = 3x² · sin(x) + x³ ≈ 0.5π, θ → ∞, a ≤ b ≠ c ± d — “quoted”",
    r"x = \frac{-b \pm \sqrt{b^2-4ac}}{2a} \quad \text{so} \; x=\sqrt[3]{8}",
    "### Heading\n- bullet one\n* bullet two\n```\ncode\n```",
    "Supercalifragilisticexpialidocious_and_an_extremely_long_token_without_spaces=42",
    "tab\tseparated; 50% of $x$ & y @ #3 | \\ `back` ~ ok",
    "ANS: s = 44.1 m\nY1=6Xsin(X)+3X^2cos(X)",
    "",
]


@pytest.mark.parametrize("raw", NASTY)
@pytest.mark.parametrize("width", [16, 22, 24, 26])
def test_output_is_calculator_safe(raw, width):
    pages, y1 = F.format_answer(raw, width, 8)
    for page in pages:
        assert len(page) <= 8
        for line in page:
            assert len(line) <= width, line
            assert line.isascii()
            assert "\\" not in line and "$" not in line and "'" not in line
            assert all(ch.isalnum() or ch in F.SAFE_PUNCT for ch in line), line


def test_latex_translated():
    out = F.normalize(r"$\frac{d}{dx} x^{2}$ and \sqrt{x+1} and \pi r^2 and \frac{a+b}{c}")
    assert out == "d/dx x^2 and sqrt(x+1) and pi r^2 and (a+b)/c"


def test_unicode_translated():
    assert F.normalize("3x² · y ≤ π √2 −1") == "3x^2 * y <= pi sqrt2 -1"


def test_prime_becomes_d_prefix():
    assert F.normalize("u'=6x, f'(x)=2") == "du=6x, df(x)=2"


MATH = [  # raw, exact normalize() output; test_cpp_parity.py runs the same raw strings
    ("3*x^2\n* cos(x)", "3*x^2\n* cos(x)"),
    ("- item\n  *   item", "- item\n* item"),
    ("x**2 + 1", "x^2 + 1"),
    ("x**2 + y**2", "x^2 + y^2"),
    ("(x+1)**2", "(x+1)^2"),
    ("x**-1 and x ** 2", "x^-1 and x ^ 2"),
    ("\\pi**2 + θ**2", "pi^2 + theta^2"),
    ("**Factor**(x-2)", "Factor(x-2)"),
    ("**Step 1:** x**2", "Step 1: x^2"),
    ("**open\nx**2", "open\nx^2"),
    ("x¹⁰ + 10⁻³ + x²", "x^(10) + 10^(-3) + x^2"),
    ("y''+y=0, f''(x)=2, u'=1", "d2y+y=0, d2f(x)=2, du=1"),
    ("1)**Factor** x", "1)Factor x"),
    ("The rule**s** are", "The rules are"),
    ("x**n + 1", "x^n + 1"),
    ("|x-3| = 5", "abs(x-3) = 5"),
    ("ln|x| + C", "ln abs(x) + C"),
    ("|2-|x|| = |-5|", "abs(2-abs(x)) = abs(-5)"),
    ("x=2 | |y|", "x=2 y"),  # odd
    ("P(A|B) = P(B|A)", "P(A B) = P(B A)"),
    ("1½ + ½", "1 1/2 + 1/2"),
    ("\\sqrt[3]{8} + \\sqrt{4}", "cbrt(8) + sqrt(4)"),
]


@pytest.mark.parametrize("raw,out", MATH)
def test_math_is_not_changed(raw, out):
    assert F.normalize(raw) == out


def test_python_power_in_plot_line():
    assert F.format_answer("ANS: 1\nY1=x**2+1", 22) == ([["ANS: 1"]], "X^2+1")


def test_bars_in_plot_line():
    assert F.format_answer("ANS: 1\nY1=|x-2|", 22) == ([["ANS: 1"]], "abs(X-2)")


def test_wrap_is_word_aware():
    assert F.wrap_line("the quick brown fox jumps over", 10) == ["the quick", "brown fox", "jumps over"]


def test_wrap_breaks_long_tokens():
    lines = F.wrap_line("a " + "x" * 30, 10)
    assert all(len(ln) <= 10 for ln in lines)
    assert "".join(lines).replace(" ", "") == "a" + "x" * 30


def test_wrap_keeps_blank_lines_inside():
    assert F.wrap("a\n\nb", 10) == ["a", "", "b"]


def test_pagination():
    lines = [str(i) for i in range(19)]
    pages = F.paginate(lines, 8)
    assert [len(p) for p in pages] == [8, 8, 3]
    assert sum(pages, []) == lines
    assert F.paginate([], 8) == [[""]]


def test_plot_line_extracted_and_normalized():
    pages, y1 = F.format_answer("1) factor\nANS: x=2\nY1 = x^2 - 5x + 6", 22, 8)
    assert y1 == "X^2-5X+6"
    assert all("Y1" not in ln for p in pages for ln in p)


@pytest.mark.parametrize("expr,ok", [
    ("x^2-5x+6", "X^2-5X+6"), ("sin(x)/x", "sin(X)/X"), ("e^(-x)", "e^(-X)"),
    ("y^2", None), ("x=3", None), ("sin(x", None), ("foo(x)", None),
    ("x^2+2 1/2", None), ("2 x + 1", "2X+1"),
])
def test_normalize_plot(expr, ok):
    assert F.normalize_plot(expr) == ok
