"""Simulated ESP32 + simulated calculator talking over the simulated link.

The calculator side follows calculator/AITUTOR.tib step by step, and the
ESP32 side follows firmware/esp32s3_calcvision/*.ino, so a protocol change
that breaks one breaks the tests.
"""
from __future__ import annotations

import math
import re
import sys
import threading
import time
from dataclasses import dataclass, field
from typing import Callable, Iterator

from . import charset, formatter, protocol as P
from .link import VAR_STRING, CalcLink, CBL2Device, LinkError, Wire
from .vision import Result

CAPTURE_S = 0.25          # OV2640 SVGA JPEG grab, typical
RENDER_S_PER_CHAR = {"ti84plus": 0.004, "ti84cse": 0.006}  # Text( draw estimate per char


# =================================================================== ESP32
class EspSim:
    """Mirrors firmware/esp32s3_calcvision: CBL2 callbacks + a solve worker."""

    def __init__(self, get_jpeg: Callable[[], bytes],
                 solver: Callable[[bytes], Result], threaded: bool = True,
                 lowercase: bool = False):
        self.get_jpeg, self.solver, self.threaded = get_jpeg, solver, threaded
        self.lowercase = lowercase
        self.job = P.Job()
        self.timings: dict[str, float] = {}
        self.result: Result | None = None
        self.cmd: list[int] = [0]
        self.pending = b""          # string for the next Get(Str1)
        self.corrupt_next = 0       # test hook: truncate N outgoing strings
        self._lock = threading.Lock()

    # --- CBL2 callbacks -------------------------------------------------
    def on_receive(self, vals: list[int]) -> None:
        self.cmd = [int(v) for v in vals] or [0]
        if self.cmd[0] == P.SNAP:
            w = self.cmd[1] if len(self.cmd) > 1 else formatter.DEFAULT_WIDTH
            h = self.cmd[2] if len(self.cmd) > 2 else formatter.DEFAULT_LINES
            self.start_job(max(8, min(w, 32)), max(2, min(h, 12)))
        elif self.cmd[0] == P.BYE:
            self.job = P.Job()

    def on_request(self, vtype: int):
        if vtype == VAR_STRING:
            out = self.pending
            if self.corrupt_next and out:
                self.corrupt_next -= 1
                out = out[:-1]
            return out
        st, self.pending = self.reply()
        return st.to_list()

    # --- job ---------------------------------------------------------------
    def start_job(self, w: int, h: int) -> None:
        with self._lock:
            self.job = P.Job(stage=1, started=time.perf_counter(), width=w)
        if self.threaded:   # the ESP32-S3 runs this on the other core
            threading.Thread(target=self._work, args=(w, h), daemon=True).start()
        else:
            self._work(w, h)

    def _work(self, w: int, h: int) -> None:
        try:
            t = time.perf_counter()
            jpeg = self.get_jpeg()
            self.timings["capture"] = max(time.perf_counter() - t, CAPTURE_S)
            self.job.stage = 3
            res = self.solver(jpeg)
            self.result = res
            self.timings["upload+llm"] = res.seconds
            self.job.stage = 4
            t = time.perf_counter()
            pages, y1 = formatter.format_answer(res.text, w, h)
            self.timings["format"] = time.perf_counter() - t
            with self._lock:
                self.job.pages, self.job.plot, self.job.stage = pages, y1, 5
        except Exception as e:  # noqa: BLE001 - shown on the calculator
            # Same short form as the firmware ("ERROR HTTP 429"); full detail to the laptop log.
            print(f"[esp32] solve failed: {e}", file=sys.stderr)
            code = getattr(e, "code", None)
            with self._lock:
                self.job.error = (f"ERROR HTTP {code}" if isinstance(code, int)
                                  else f"ERROR {type(e).__name__}")[:40]
                self.job.stage = -1

    def reply(self) -> tuple[P.Status, bytes]:
        j, cmd = self.job, self.cmd
        if j.stage == 0:
            return P.Status(P.IDLE), b""
        if 1 <= j.stage <= 4:
            return P.Status(P.BUSY, j.stage, int(time.perf_counter() - j.started)), b""
        if j.stage == -1:
            s = charset.encode_page([j.error], len(j.error))
            return P.Status(P.ERROR, 0, 0, len(j.error)), s
        if cmd[0] == P.PLOT_REQ:
            if not j.plot:
                return P.Status(P.PLOT, 0), b""
            s = charset.encode_plot(j.plot)
            return P.Status(P.PLOT, 1, 0, len(charset.decode(s))), s
        page = cmd[1] if cmd[0] == P.PAGE_REQ and len(cmd) > 1 else 1
        page = max(1, min(page, len(j.pages)))
        lines = j.pages[page - 1]
        s = charset.encode_page(lines, j.width, self.lowercase)
        return P.Status(P.PAGE, page, len(j.pages), j.width * len(lines)), s


# =================================================================== Calculator
@dataclass
class Screen:
    width: int
    rows: int
    lines: list[str] = field(default_factory=list)

    def show(self, lines: list[str]) -> None:
        self.lines = [ln[: self.width] for ln in lines][: self.rows]

    def render(self) -> str:
        bar = "+" + "-" * self.width + "+"
        body = [f"|{ln:<{self.width}}|" for ln in self.lines]
        body += [f"|{'':<{self.width}}|"] * (self.rows - len(body))
        return "\n".join([bar, *body, bar])


# Text( small font on the graph screen; must match calculator/AITUTOR*.tib
MODELS = {
    "ti84plus": dict(width=22, lines=8, rows=10),   # TI-84 Plus / Silver Ed., 96x64 px
    "ti84cse": dict(width=26, lines=10, rows=12),   # TI-84 Plus C Silver Ed., 320x240 px
}


@dataclass
class CalcSim:
    """Step-by-step mirror of calculator/AITUTOR.tib."""
    link: CalcLink
    model: str = "ti84plus"
    out: Callable[[str], None] = print
    retries: int = 3
    poll_s: float = 0.2

    def __post_init__(self):
        g = MODELS[self.model]
        self.W, self.H = g["width"], g["lines"]
        self.screen = Screen(g["width"], g["rows"])
        self.chars_rendered = 0
        self.stats = {"retries": 0, "polls": 0}
        self.link_s = {"poll": 0.0, "answer": 0.0}  # simulated wire time by purpose

    def _draw(self, lines):
        self.screen.show(lines)
        self.out(self.screen.render())

    def exchange(self, cmd: list[int]) -> tuple[P.Status, bytes]:
        """Send(L1), Get(L1), and Get(Str1) when N>0; retried on any mismatch."""
        last = None
        t0 = self.link.wire.clock
        for _ in range(self.retries):
            try:
                self.link.send_list(cmd)
                st = P.Status.from_list(self.link.get_list())
                s = b""
                if st.n:
                    s = self.link.get_string()
                    if len(charset.decode(s)) != st.n:
                        raise ValueError(f"length {len(charset.decode(s))} != {st.n}")
                kind = "poll" if st.type == P.BUSY else "answer"
                self.link_s[kind] += self.link.wire.clock - t0
                return st, s
            except (ValueError, LinkError) as e:
                last = e
                self.stats["retries"] += 1
        raise LinkError(f"link failed after {self.retries} tries: {last}")

    def header(self, page=None, total=None) -> str:
        right = f"{page}/{total}" if page else ""
        return f"AI TUTOR{right:>{self.W - 8}}"

    def menu(self):
        self._draw([self.header(), "SNAP A PRACTICE", "PROBLEM TO LEARN", "NOT FOR EXAMS",
                    "ENTER=TAKE PHOTO", "0=LAST ANSWER", "CLEAR=QUIT"])

    def run(self, keys: Iterator[str], timeout_s: float = 600) -> str:
        """Keys: ENTER, 0, RIGHT/DOWN, LEFT/UP, GRAPH, CLEAR."""
        self.menu()
        for key in keys:
            if key == "CLEAR":
                self._draw(["DONE"])
                return "quit"
            if key in ("ENTER", "0"):
                if key == "ENTER":
                    self.exchange([P.SNAP, self.W, self.H])
                self.wait_and_page(keys, timeout_s)
                return "done"
        return "eof"

    def wait_and_page(self, keys, timeout_s):
        t0 = time.perf_counter()
        st, s = self.exchange([P.PAGE_REQ, 1])
        shown = None
        while st.type == P.BUSY:
            self.stats["polls"] += 1
            if (st.a, st.b) != shown:  # the calculator redraws every poll; skip repeats here
                shown = (st.a, st.b)
                self._draw([self.header(), "", P.STAGES.get(st.a, "WORKING") + "...", f"{st.b} S"])
            if time.perf_counter() - t0 > timeout_s:
                self._draw([self.header(), "TIMED OUT"])
                return
            time.sleep(self.poll_s)
            st, s = self.exchange([P.PAGE_REQ, 1])
        if st.type == P.ERROR:
            self._draw([self.header(), charset.decode_plot(s)])
            return
        if st.type == P.IDLE:
            self._draw([self.header(), "NO ANSWER YET"])
            return
        page = 1
        while True:
            lines = charset.decode_page(s, self.W)
            self.chars_rendered += st.n
            footer = "<> PAGE GRAPH CLEAR" if st.b > 1 else "GRAPH  CLEAR=QUIT"
            self._draw([self.header(st.a, st.b), *lines] + [""] * (self.H - len(lines)) + [footer])
            key = next(keys, "CLEAR")
            if key == "CLEAR":
                return
            if key == "GRAPH":
                pst, ps = self.exchange([P.PLOT_REQ])
                if pst.a:
                    expr = charset.decode_plot(ps)
                    self.out(f"Y1={expr}\n" + ascii_plot(expr, self.W, self.H))
                else:
                    self.out("(NO GRAPH FOR THIS ONE)")
            elif key in ("RIGHT", "DOWN", "ENTER") and page < st.b:
                page += 1
            elif key in ("LEFT", "UP") and page > 1:
                page -= 1
            st, s = self.exchange([P.PAGE_REQ, page])


def ascii_plot(expr: str, w: int = 24, h: int = 8, xmin=-10.0, xmax=10.0) -> str:
    """Rough terminal preview of what the TI graph screen will show."""
    py = expr.replace("^", "**").replace("~", "-").replace("e^(", "exp(")
    py = re.sub(r"(\d|X|\))(?=[A-Za-z(]|X)", r"\1*", py)
    py = re.sub(r"(\d|X|\))(?=X|pi)", r"\1*", py)
    py = py.replace("e**(", "exp(").replace("log(", "log10(")
    env = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "ln": math.log,
           "log10": math.log10, "sqrt": math.sqrt, "abs": abs, "exp": math.exp, "pi": math.pi}
    ys = []
    for i in range(w):
        x = xmin + (xmax - xmin) * i / (w - 1)
        try:
            ys.append(float(eval(py, {"__builtins__": {}}, {**env, "X": x})))
        except Exception:  # noqa: BLE001
            ys.append(float("nan"))
    good = [y for y in ys if y == y and abs(y) < 1e9]
    if not good:
        return "(cannot plot)"
    lo, hi = min(good), max(good)
    hi = lo + 1 if hi == lo else hi
    grid = [[" "] * w for _ in range(h)]
    for i, y in enumerate(ys):
        if y == y and abs(y) < 1e9:
            r = h - 1 - int(round((y - lo) / (hi - lo) * (h - 1)))
            grid[r][i] = "*"
    return "\n".join("".join(r) for r in grid)


# =================================================================== wiring
def build(get_jpeg, solver, wire: Wire | None = None, model="ti84plus",
          out=print, threaded=True, poll_s=0.2):
    esp = EspSim(get_jpeg, solver, threaded=threaded)
    wire = wire or Wire()
    link = CalcLink(wire, CBL2Device(esp.on_receive, esp.on_request))
    calc = CalcSim(link, model=model, out=out, poll_s=poll_s)
    return esp, calc, wire
