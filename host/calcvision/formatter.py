"""Turn an LLM answer into calculator-safe ASCII lines and pages.

The same rules are ported to C++ in firmware/esp32s3_calcvision/formatter.h.
Keep the two in sync: tests/test_formatter.py pins the behaviour.
"""
from __future__ import annotations

import re
import unicodedata

DEFAULT_WIDTH = 24
DEFAULT_LINES = 8

# Characters the calculator charset can show (see charset.py). Everything else
# is translated or dropped by normalize().
SAFE_PUNCT = set("+-*/^=().,!?<>[]{}: ")

# LaTeX commands -> TI-friendly ASCII. Applied before generic stripping.
LATEX_WORDS = {
    r"\cdot": "*", r"\times": "*", r"\div": "/", r"\pm": "+-", r"\mp": "-+",
    r"\pi": "pi", r"\theta": "theta", r"\alpha": "alpha", r"\beta": "beta",
    r"\Delta": "delta", r"\delta": "delta", r"\lambda": "lambda", r"\mu": "mu",
    r"\omega": "omega", r"\infty": "inf", r"\leq": "<=", r"\le": "<=",
    r"\geq": ">=", r"\ge": ">=", r"\neq": "!=", r"\ne": "!=",
    r"\approx": "~=", r"\to": "->", r"\rightarrow": "->", r"\Rightarrow": "=>",
    r"\implies": "=>", r"\sin": "sin", r"\cos": "cos", r"\tan": "tan",
    r"\ln": "ln", r"\log": "log", r"\exp": "exp", r"\int": "int",
    r"\sum": "sum", r"\lim": "lim", r"\quad": " ", r"\qquad": " ",
    r"\,": " ", r"\;": " ", r"\!": "", r"\left": "", r"\right": "",
    r"\displaystyle": "", r"\text": "", r"\mathrm": "", r"\mathbf": "",
}

UNICODE_MAP = {
    "×": "*", "·": "*", "⋅": "*", "÷": "/", "−": "-", "–": "-", "—": "-",
    "±": "+-", "√": "sqrt", "∛": "cbrt", "π": "pi", "θ": "theta", "α": "alpha",
    "β": "beta", "Δ": "delta", "δ": "delta", "λ": "lambda", "μ": "mu",
    "ω": "omega", "∞": "inf", "≤": "<=", "≥": ">=", "≠": "!=", "≈": "~=",
    "→": "->", "⇒": "=>", "∫": "int", "∑": "sum", "°": " deg", "′": "'",
    "²": "^2", "³": "^3", "¹": "^1", "⁰": "^0", "⁴": "^4", "⁵": "^5",
    "⁶": "^6", "⁷": "^7", "⁸": "^8", "⁹": "^9", "⁻": "-", "½": "1/2",
    "¼": "1/4", "¾": "3/4", "‘": "", "’": "", "“": "", "”": "",
    "…": "...", "•": "-", "∙": "*",
}

# ASCII the calculator can't show -> nearest safe text.
ASCII_FIX = {
    '"': "", "'": "", "`": "", "_": " ", "\\": "", "&": "and",
    "@": "at", "#": "no.", "$": "", "%": "pct", ";": ",", "~": "~",
    "\t": " ",
}


def _group(x: str) -> str:
    x = x.strip()
    return x if re.fullmatch(r"[A-Za-z0-9.]+", x) else f"({x})"


def _frac(m: re.Match) -> str:
    return f"{_group(m.group(1))}/{_group(m.group(2))}"


def _sqrt(m: re.Match) -> str:
    return f"{'cbrt' if (m.group(1) or '').strip() == '3' else 'sqrt'}({m.group(2)})"


# After a letter, digit or ")", an exponent is a digit, "(", "-" or one letter: "1)**Factor**" is bold.
_POWER = re.compile(r"(?<=[A-Za-z0-9)])\*\*(?=[0-9(-]|[A-Za-z](?![A-Za-z]|\*\*))|(?<= )\*\*(?= )")


def _stars(line: str) -> str:
    """`**` is a power in x**2 and x ** 2; otherwise it is a Markdown bold marker and is dropped."""
    bold = False

    # shortcut: **x**2** and x**sin(x) lose the power, and 1)**2x** gains one; pair the markers if models do it.
    def sub(m: re.Match) -> str:
        nonlocal bold
        if not bold and _POWER.match(line, m.start()):
            return "^"
        bold = not bold
        return ""

    return re.sub(r"\*\*", sub, line)


def _bars(line: str) -> str:
    """|x-3| -> abs(x-3). A bar with no partner, as in an odd count or P(A|B), becomes a space."""
    parts = line.split("|")
    if len(parts) % 2 == 0:
        return " ".join(parts)
    open_ = parts[:1]  # open_[1:] is the text after each bar still waiting for its partner
    for part in parts[1:]:
        inner = open_[-1].strip()
        if len(open_) > 1 and _is_whole(inner):
            open_.pop()
            gap = " " if open_[-1][-1:].isalpha() else ""  # ln|x| -> ln abs(x)
            open_[-1] += f"{gap}abs({inner}){part}"
        else:
            open_.append(part)
    return " ".join(open_)


def _is_whole(expr: str) -> bool:
    """False for text that cannot be all of what is between two bars: empty, "2-", "B)=P(B"."""
    depth = 0
    for ch in expr:
        depth += (ch == "(") - (ch == ")")
        if depth < 0:
            return False
    return depth == 0 and expr != "" and expr[-1] not in "+-*/^="


def normalize(text: str) -> str:
    """Strip LaTeX/markdown/unicode; return plain ASCII using the safe charset.

    Newlines are kept as line separators.
    """
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    # Markdown wrappers.
    t = re.sub(r"```[a-zA-Z]*", "", t)
    t = t.replace("__", "")
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"^\s*([-*])\s+", r"\1 ", t, flags=re.M)  # "* cos(x)" may be a product: keep the sign
    # LaTeX math delimiters.
    t = t.replace("$$", "").replace("\\[", "").replace("\\]", "")
    t = t.replace("\\(", "").replace("\\)", "")
    t = re.sub(r"(?<!\\)\$", "", t)
    # Structural LaTeX (repeat for nesting).
    for _ in range(4):
        t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", _frac, t)
        t = re.sub(r"\\sqrt\s*(?:\[([^\]]*)\]\s*)?\{([^{}]*)\}", _sqrt, t)
        t = re.sub(r"\^\s*\{([^{}]*)\}", lambda m: "^(" + m.group(1) + ")"
                   if len(m.group(1)) > 1 else "^" + m.group(1), t)
        t = re.sub(r"_\s*\{([^{}]*)\}", lambda m: m.group(1), t)
        t = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\s*\{([^{}]*)\}",
                   lambda m: m.group(1), t)
    for k in sorted(LATEX_WORDS, key=len, reverse=True):
        guard = r"(?![a-zA-Z])" if k[-1].isalpha() else ""
        t = re.sub(re.escape(k) + guard, lambda _m, v=LATEX_WORDS[k]: v, t)
    t = re.sub(r"\\[a-zA-Z]+", "", t)       # unknown commands
    t = t.replace("\\", "")
    # Unicode. A run of superscripts is one exponent: 10⁻³ -> 10^(-3).
    t = re.sub("[⁰¹²³⁴-⁹⁻]{2,}", lambda m: "^(" + unicodedata.normalize("NFKD", m.group()) + ")", t)
    t = re.sub("(?<=[0-9])(?=[½¼¾])", " ", t)  # 1½ is 1 1/2, not 11/2
    t = "".join(UNICODE_MAP.get(ch, ch) for ch in t)
    # The TI charset has no apostrophe: write a derivative prime as d-prefix
    # (u' -> du, f'(x) -> df(x), y'' -> d2y); the prompt already asks for d/dx notation.
    t = re.sub(r"([A-Za-z])('+)", lambda m: "d" + (str(len(m.group(2))) if len(m.group(2)) > 1 else "")
               + m.group(1), t)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if ord(ch) < 128)
    # After LaTeX and Unicode, so \pi**2 and θ**2 are seen as a letter and a power.
    t = "\n".join(_bars(_stars(line)) for line in t.split("\n"))
    # ASCII the calculator can't render.
    out = []
    for ch in t:
        if ch == "\n" or ch.isalnum() or ch in SAFE_PUNCT:
            out.append(ch)
        elif ch in ASCII_FIX:
            out.append(ASCII_FIX[ch])
        else:
            out.append(" ")
    t = "".join(out).replace("~", "=")  # '~=' -> '==' would be odd; use '='
    t = t.replace("==", "=")
    # Tidy spaces and blank lines.
    t = re.sub(r"[ ]{2,}", " ", t)
    t = "\n".join(line.strip() for line in t.split("\n"))
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def wrap_line(line: str, width: int = DEFAULT_WIDTH) -> list[str]:
    """Word-aware hard wrap; tokens longer than width are split."""
    if not line:
        return [""]
    lines: list[str] = []
    cur = ""
    for word in line.split(" "):
        while word:
            if not cur:
                cur, word = word[:width], word[width:]
                if word:
                    lines.append(cur)
                    cur = ""
            elif len(cur) + 1 + len(word) <= width:
                cur, word = cur + " " + word, ""
            elif len(word) > width and width - len(cur) - 1 >= 4:
                room = width - len(cur) - 1  # fill the line, break the token
                lines.append(cur + " " + word[:room])
                cur, word = "", word[room:]
            else:
                lines.append(cur)
                cur = ""
    if cur:
        lines.append(cur)
    return lines or [""]


def wrap(text: str, width: int = DEFAULT_WIDTH) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        lines.extend(wrap_line(raw, width))
    while lines and not lines[-1]:
        lines.pop()
    return lines


def paginate(lines: list[str], per_page: int = DEFAULT_LINES) -> list[list[str]]:
    pages = [lines[i:i + per_page] for i in range(0, len(lines), per_page)]
    return pages or [[""]]


_Y1 = re.compile(r"^\s*Y1\s*=\s*(.+?)\s*$", re.M)


def split_plot(text: str) -> tuple[str, str | None]:
    """Pull an optional `Y1=...` line out of the answer."""
    m = _Y1.search(text)
    if not m:
        return text, None
    expr = m.group(1)
    body = (text[:m.start()] + text[m.end():]).strip()
    return body, expr


def format_answer(raw: str, width: int = DEFAULT_WIDTH,
                  per_page: int = DEFAULT_LINES) -> tuple[list[list[str]], str | None]:
    """Full pipeline: raw LLM text -> (pages, optional Y1 expression)."""
    clean = normalize(raw)
    body, y1 = split_plot(clean)
    if y1 is not None:
        y1 = normalize_plot(y1)
    return paginate(wrap(body, width), per_page), y1


_PLOT_OK = re.compile(r"^[0-9X+\-*/^().a-z ]+$")


def normalize_plot(expr: str) -> str | None:
    """Make a Y1 expression graphable on the TI, or return None.

    Accepts x or X, implicit multiplication, and the functions the charset
    maps to TI tokens. Anything else (other variables, '=') -> None.
    """
    if re.search(r"[0-9.] +[0-9.]", expr):  # 1 1/2 would become 11/2
        return None
    e = expr.strip().replace(" ", "")
    e = re.sub(r"(?<![a-z])x(?![a-z])", "X", e)
    e = e.replace("**", "^")
    if not e or not _PLOT_OK.match(e):
        return None
    words = re.findall(r"[a-z]+", e)
    allowed = {"sin", "cos", "tan", "ln", "log", "sqrt", "abs", "pi", "e"}
    if any(w not in allowed for w in words):
        return None
    if re.search(r"(?<![a-z])e(?![a-z]|\^\()", e):  # lone e: only e^( is graphable
        return None
    if e.count("(") != e.count(")"):
        return None
    return e
