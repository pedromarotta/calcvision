# SPDX-License-Identifier: GPL-3.0-only
"""TI-84 Plus <-> Mac over direct USB (silent link via tilibs).

  bridge.py install   build AIASK/AIREAD and send them (refuses to replace existing)
  bridge.py once      read Str7 (question) -> ask MOCK server -> write Str8 (answer pages)
  bridge.py once --live   same, but a real model answers (GEMINI_API_KEY, or the `claude` CLI)
  bridge.py ask "2*X+6=10"   print what a real model's answer looks like on the TI, no calculator
  bridge.py watch     poll Str7 every ~1 s and answer each new question (Ctrl-C to stop)
  bridge.py demo      preload the fixed DEMO_ANSWER into Str8 (staged demo: AIASK shows it right after the question)
  bridge.py selftest  offline encode/decode checks, no calculator

The calculator must be idle on the home screen during a transfer (no program running).
Str7/Str8 are reserved for this demo; the bridge only ever replaces Str8 (and AIASK/AIREAD
with --reinstall). Run with build/.venv/bin/python (tivars).
"""
import os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from pathlib import Path
from tivars import TIProgram, TIString
from tivars.models import TI_84P

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
from calcvision.charset import decode, encode_page  # noqa: E402
from calcvision.formatter import format_answer, wrap  # noqa: E402
from calcvision.vision import solve  # noqa: E402

TIUSB = HERE / "build" / "tiusb"
SERVER = os.environ.get("PLANB_URL", "http://127.0.0.1:8787")
WIDTH, MAX_LINES = 16, 96  # 96 lines = ~14 screens; Str8 stays ~1.5 KB of the TI's RAM
QUESTION_OK = re.compile(r"^[ A-Z0-9()+*/^=<>.,:\-]{1,240}$")  # same contract as server.mjs


def tiusb(*args):
    r = subprocess.run([str(TIUSB), *args], capture_output=True, text=True)
    noise = ("CRITICAL", "ticables-WARNING", "libusb: warning")
    err = "\n".join(l for l in r.stderr.splitlines() if l.strip() and not any(n in l for n in noise))
    if r.returncode:
        raise RuntimeError(f"tiusb {' '.join(args)} failed ({r.returncode}): {err}")
    return r.stdout


def question_text(tokens: bytes) -> str:
    return "".join(decode(tokens)).replace("~", "-").strip()  # ~ = TI negation token


GREETINGS = {"HOLA", "BUENAS", "BUEN DIA", "HI", "HELLO"}

# Staged demo (bridge.py demo): this fixed answer is preloaded into Str8, so AIASK shows it
# whatever is typed. It is NOT computed live; say so if the demo is shown as real.
DEMO_QUESTION = "SOLUCIONES DE SIN(X)=X/100"  # typed on the TI with the [SIN] key
DEMO_ANSWER = ("SIN<=1, ASI QUE\n-100<=X<=100.\nX>0: 1 CORTE EN\n(0,PI) Y 2 EN\nCADA UNO DE 15\n"
               "ARCOS = 31.\nTOTAL 31+31+1=63")  # 7 lines = 1 screen; 15 arcs end at 31PI < 100 < 32PI


def greeting(question: str):
    """Letters-only input (a greeting or a name) gets a local demo greeting, not the MOCK."""
    if not re.fullmatch(r"[A-Z ]{1,24}", question):
        return None
    who = "" if question in GREETINGS else f" {question}"
    return f"HOLA{who}! COMO VA? CON QUE TE PUEDO AYUDAR?"


def answer_tokens(question: str, body: str, echo=True) -> bytes:
    lines = wrap(f"Q: {question}\n{body}" if echo else body, WIDTH)[:MAX_LINES]
    return encode_page(lines, WIDTH)  # every line padded to 16 tokens, words not split


def ask_mock(question: str) -> str:
    url = f"{SERVER}/gpt/ask?question={urllib.parse.quote(question)}"
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            if not r.headers.get("Content-Type", "").startswith("text/plain"):
                return "BAD RESPONSE TYPE"
            return r.read(2048).decode("ascii")
    except Exception as e:  # shown on the TI, never a stack trace
        return f"SERVER ERROR {getattr(e, 'code', '')}".strip()


def ask_live(question: str) -> str:
    """Draw the question on a white image, so it goes through the same path as a photo."""
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(40)
    text = "\n".join(wrap(question, 40))
    img = Image.new("RGB", (1024, 80 + 50 * (text.count("\n") + 1)), "white")
    ImageDraw.Draw(img).text((40, 30), text, fill="black", font=font)
    buf = BytesIO(); img.save(buf, "JPEG", quality=90)
    try:
        pages, _ = format_answer(solve(buf.getvalue()).text, WIDTH)
        return "\n".join(line for page in pages for line in page)
    except Exception as e:  # shown on the TI, never a stack trace
        print("live answer failed:", e, file=sys.stderr)
        return "NO ANSWER. TRY AGAIN"


def read_question() -> bytes:
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "q.8xs"
        tiusb("get", "Str7", str(q))
        s = TIString(); s.load_from_file(open(q, "rb"))
        return bytes(s.data)


def once(live=False):
    answer(read_question(), ask_live if live else ask_mock)


def watch():
    # shortcut: the same question typed twice in a row is not re-answered (Str7 unchanged).
    last = None
    while last is None:
        try: last = read_question()
        except RuntimeError: time.sleep(1)  # TI busy (program running) or Str7 missing yet
    print("watching Str7; current question already answered:", repr(question_text(last)), flush=True)
    while True:
        try:
            q = read_question()
            if q != last:
                answer(q); last = q
                print(">>> ANSWER READY - on the TI run PRGM AIREAD", flush=True)
        except RuntimeError as e:
            print("waiting (TI busy):", str(e).splitlines()[-1][:80], flush=True)
        time.sleep(1)


def answer(tokens: bytes, ask=ask_mock):
    with tempfile.TemporaryDirectory() as d:
        question = question_text(tokens)
        print("question from TI:", repr(question), flush=True)
        hello = greeting(question)
        body = hello or (ask(question) if QUESTION_OK.match(question) else
                         "UNSUPPORTED CHARACTERS. USE A-Z 0-9 ( ) + - * / ^ = < > . , :")
        print("answer:", repr(body))
        a = TIString(name="Str8"); a.data = answer_tokens(question, body, echo=not hello)
        out = Path(d) / "Str8.8xs"; a.save(str(out))
        print(tiusb("put", str(out), "--overwrite", "Str8").strip(),
              f"{len(a.data)} tokens, {len(a.data) // WIDTH} lines, {-(-len(a.data) // (WIDTH * 7))} screens")


def build_program(name):
    # tivars 1.1.1 spells the Pause token "Pause " (trailing space); plain "Pause" becomes
    # P + lowercase "ause" and the TI throws a syntax error. The roundtrip check cannot see
    # that, so also reject lowercase-letter tokens (0xBB 0xB0..0xCA): our programs use none.
    src = (HERE / f"{name}.tib").read_text().rstrip("\n")
    p = TIProgram(name=name); p.load_string(src, model=TI_84P)
    assert p.string() == src, f"{name} tokenizer roundtrip mismatch"
    d = bytes(p.data)
    bad = [i for i in range(len(d) - 1) if d[i] == 0xBB and 0xB0 <= d[i + 1] <= 0xCA]
    assert not bad, f"{name}: lowercase tokens at bytes {bad} (keyword mis-tokenized?)"
    return p


def demo():
    with tempfile.TemporaryDirectory() as d:
        a = TIString(name="Str8"); a.data = answer_tokens("", DEMO_ANSWER, echo=False)
        out = Path(d) / "Str8.8xs"; a.save(str(out))
        print(tiusb("put", str(out), "--overwrite", "Str8").strip(), f"demo answer preloaded, {len(a.data) // WIDTH} lines")


def install(reinstall=False):
    for name in ("AIASK", "AIREAD"):
        p = build_program(name)
        path = HERE / "build" / f"{name}.8xp"; p.save(str(path))
        print(tiusb("put", str(path), *(["--overwrite", name] if reinstall else [])).strip())


def selftest():
    q = TIString(); q.load_string("SOLVE X^2+2*X-3=0", model=TI_84P)
    assert question_text(bytes(q.data)) == "SOLVE X^2+2*X-3=0"
    neg = TIString(); neg.load_string("~5+X", model=TI_84P)  # ~ is tivars' spelling of the negation token
    assert question_text(bytes(neg.data)) == "-5+X", question_text(bytes(neg.data))
    t = answer_tokens("2+2", "MOCK ONLY. " + "WORD " * 40)
    assert len(t) % WIDTH == 0 and t[:5] == bytes([0x51, 0x3E, 0x29, 0x32, 0x70])  # "Q: 2+"
    lines = ["".join(decode(t[i:i + WIDTH])) for i in range(0, len(t), WIDTH)]
    assert " ".join(lines).split() == ("Q: 2+2 MOCK ONLY. " + "WORD " * 40).split()  # no word split across lines
    assert not QUESTION_OK.match("solve x") and QUESTION_OK.match("2+2")
    assert greeting("LOLA") == "HOLA LOLA! COMO VA? CON QUE TE PUEDO AYUDAR?"
    assert greeting("HOLA").startswith("HOLA! ") and greeting("2*X+6=10") is None
    g = answer_tokens("LOLA", greeting("LOLA"), echo=False)
    assert "".join(decode(g)).split() == greeting("LOLA").split()  # ! and ? are TI tokens
    for name in ("AIASK", "AIREAD"):
        build_program(name)
    from calcvision.charset import SINGLE
    assert set(DEMO_ANSWER) - {"\n"} <= set(SINGLE) and set(DEMO_QUESTION) <= set(SINGLE)  # no '?' fallbacks
    d = answer_tokens("", DEMO_ANSWER, echo=False)
    assert "".join(decode(d[:WIDTH]))[-1] == " "  # col 16 of row 1 is under the TI busy indicator
    assert ["".join(decode(d[i:i + WIDTH])).rstrip() for i in range(0, len(d), WIDTH)] == wrap(DEMO_ANSWER, WIDTH)
    assert all(bytes([0xD8]) in bytes(build_program(n).data) for n in ("AIASK", "AIREAD"))  # real Pause token
    print("bridge selftest PASS")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "once": once("--live" in sys.argv)
    elif cmd == "ask" and len(sys.argv) > 2:
        t = answer_tokens(sys.argv[2], ask_live(sys.argv[2]))
        print("\n".join("".join(decode(t[i:i + WIDTH])) for i in range(0, len(t), WIDTH)))
    elif cmd == "watch": watch()
    elif cmd == "demo": demo()
    elif cmd == "install": install("--reinstall" in sys.argv)
    elif cmd == "selftest": selftest()
    else: sys.exit(__doc__)
