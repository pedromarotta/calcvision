"""Photo of a problem -> short ASCII solution, via a vision LLM.

Providers: anthropic (default), openai, claude-cli (local `claude -p`), mock.
Keys come from the environment or the macOS Keychain and are never printed.
"""
from __future__ import annotations

import base64
import io
import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

PROMPT_FILE = Path(__file__).resolve().parents[2] / "shared" / "system_prompt.txt"
SYSTEM_PROMPT = PROMPT_FILE.read_text().strip()
USER_PROMPT = "Solve the problem in this photo for a student. Follow the format rules exactly."

ANTHROPIC_MODEL = "claude-opus-5-5"
OPENAI_MODEL = os.environ.get("CALCVISION_OPENAI_MODEL", "gpt-5-mini")
MAX_SIDE = 1024  # the ESP32 sends SVGA (800x600); keep the laptop path comparable


@dataclass
class Result:
    text: str
    provider: str
    model: str
    seconds: float
    image_bytes: int


def get_key(name: str) -> str | None:
    """Env var first, then macOS Keychain generic password (service=name)."""
    if os.environ.get(name):
        return os.environ[name]
    if shutil.which("security"):
        for args in (["-s", name], ["-a", name]):
            try:
                out = subprocess.run(["security", "find-generic-password", *args, "-w"],
                                     capture_output=True, text=True, timeout=10)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout.strip()
    return None


def load_jpeg(path: str | Path) -> bytes:
    """Read an image, downscale to MAX_SIDE, return JPEG bytes."""
    from PIL import Image
    img = Image.open(path)
    img = img.convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return buf.getvalue()


def webcam_jpeg(index: int = 0) -> bytes:
    """Grab one frame from a webcam (needs `pip install opencv-python`)."""
    import cv2  # optional dependency
    cap = cv2.VideoCapture(index)
    try:
        for _ in range(5):  # let auto-exposure settle
            ok, frame = cap.read()
        if not ok:
            raise RuntimeError("webcam read failed")
    finally:
        cap.release()
    ok, enc = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    if not ok:
        raise RuntimeError("jpeg encode failed")
    return enc.tobytes()


# ------------------------------------------------------------------ providers
def solve_anthropic(jpeg: bytes, model: str = ANTHROPIC_MODEL, effort: str = "low") -> str:
    import anthropic
    key = get_key("ANTHROPIC_API_KEY")
    client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
    resp = client.beta.messages.create(
        model=model,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        output_config={"effort": effort},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                         "data": base64.b64encode(jpeg).decode()}},
            {"type": "text", "text": USER_PROMPT},
        ]}],
    )
    if resp.stop_reason == "refusal":
        return "ANS: could not answer this one, try another photo"
    return "".join(b.text for b in resp.content if b.type == "text")


def solve_openai(jpeg: bytes, model: str = OPENAI_MODEL) -> str:
    import openai
    key = get_key("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=key) if key else openai.OpenAI()
    url = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": [
                {"type": "text", "text": USER_PROMPT},
                {"type": "image_url", "image_url": {"url": url}},
            ]},
        ],
    )
    return resp.choices[0].message.content or ""


def solve_claude_cli(jpeg: bytes, timeout: int = 240) -> str:
    """Local fallback with no API key: the Claude Code CLI reads the image file."""
    import tempfile
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("claude CLI not found")
    with tempfile.TemporaryDirectory() as d:
        img = Path(d) / "problem.jpg"
        img.write_bytes(jpeg)
        prompt = (f"{SYSTEM_PROMPT}\n\nThe photo is the image file {img}. Read it, then "
                  f"{USER_PROMPT[0].lower()}{USER_PROMPT[1:]} Output only the answer text.")
        out = subprocess.run([exe, "-p", prompt, "--allowedTools", "Read",
                              "--add-dir", d],
                             capture_output=True, text=True, timeout=timeout, cwd=d)
    if out.returncode != 0:
        raise RuntimeError(f"claude -p failed ({out.returncode}): {out.stderr[-300:]}")
    return out.stdout.strip()


MOCK_ANSWERS = {
    "quadratic": "1) x^2 - 5x + 6 = 0\n2) Factor: (x-2)(x-3)=0\n3) Each factor = 0\nANS: x=2 or x=3\nY1=X^2-5X+6",
    "derivative": "1) f(x)=3x^2 sin(x)\n2) Product rule: (uv)'=u'v+uv'\n3) u=3x^2, u'=6x\n4) v=sin(x), v'=cos(x)\nANS: f'(x)=6x sin(x)+3x^2 cos(x)\nY1=6Xsin(X)+3X^2cos(X)",
    "integral": "1) int(2x+1,x,0,3)\n2) Antiderivative: x^2+x\n3) (9+3)-(0+0)\nANS: 12",
    "kinematics": "1) u=0, a=9.8 m/s^2, t=3 s\n2) s=ut+(1/2)at^2\n3) s=0+0.5*9.8*9\nANS: s=44.1 m",
}


def solve_mock(jpeg: bytes, hint: str = "") -> str:
    for k, v in MOCK_ANSWERS.items():
        if k in hint:
            return v
    return MOCK_ANSWERS["quadratic"]


def available_provider() -> str:
    if get_key("ANTHROPIC_API_KEY"):
        return "anthropic"
    if get_key("OPENAI_API_KEY"):
        return "openai"
    if shutil.which("claude"):
        return "claude-cli"
    return "mock"


def solve(jpeg: bytes, provider: str = "auto", hint: str = "", **kw) -> Result:
    if provider == "auto":
        provider = available_provider()
    t0 = time.perf_counter()
    if provider == "anthropic":
        model = kw.get("model") or ANTHROPIC_MODEL
        text = solve_anthropic(jpeg, model=model, effort=kw.get("effort", "low"))
    elif provider == "openai":
        model = kw.get("model") or OPENAI_MODEL
        text = solve_openai(jpeg, model=model)
    elif provider == "claude-cli":
        model = "claude CLI default"
        text = solve_claude_cli(jpeg)
    elif provider == "mock":
        model = "mock"
        text = solve_mock(jpeg, hint)
    else:
        raise ValueError(f"unknown provider {provider}")
    return Result(text, provider, model, time.perf_counter() - t0, len(jpeg))
