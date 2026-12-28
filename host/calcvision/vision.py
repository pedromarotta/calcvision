"""Photo of a problem -> short ASCII solution, via a vision LLM.

Providers: gemini (default when GEMINI_API_KEY exists), anthropic, openai,
claude-cli (local `claude -p`), mock.
Keys come from the environment or the macOS Keychain and are never printed.
"""
from __future__ import annotations

import base64
import io
import json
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
GEMINI_MODEL = "gemini-3.5-flash"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GEMINI_MAX_TOKENS = 1024
GEMINI_TEMPERATURE = 0.2
REFUSAL_TEXT = "ANS: could not answer this one, try another photo"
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
    from PIL import Image, ImageOps
    img = ImageOps.exif_transpose(Image.open(path))  # phones store the photo sideways plus a rotation tag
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
        return REFUSAL_TEXT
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


def gemini_thinking_config(model: str) -> dict:
    """Least thinking each model family allows, to keep latency low.

    Gemini 2.5 Flash takes a token budget (0 = off); Gemini 3.x takes a level.
    """
    if model.startswith("gemini-2"):
        return {"thinkingBudget": 0}
    return {"thinkingLevel": "minimal"}


def gemini_request(jpeg: bytes, model: str = GEMINI_MODEL) -> tuple[str, dict]:
    """(url, JSON body) for a generateContent call. The key goes in a header, never the URL."""
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [
            {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(jpeg).decode()}},
            {"text": USER_PROMPT},
        ]}],
        "generationConfig": {
            "temperature": GEMINI_TEMPERATURE,
            "maxOutputTokens": GEMINI_MAX_TOKENS,
            "thinkingConfig": gemini_thinking_config(model),
        },
    }
    return GEMINI_URL.format(model=model), body


def gemini_text(resp: dict) -> str:
    """Answer text from a generateContent response (thought parts skipped)."""
    if resp.get("promptFeedback", {}).get("blockReason"):
        return REFUSAL_TEXT
    cands = resp.get("candidates") or []
    if not cands:
        return REFUSAL_TEXT
    cand = cands[0]
    parts = (cand.get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    if not text.strip() and cand.get("finishReason") in ("SAFETY", "RECITATION", "PROHIBITED_CONTENT",
                                                          "BLOCKLIST", "SPII", "IMAGE_SAFETY"):
        return REFUSAL_TEXT
    if not text.strip():
        raise RuntimeError(f"gemini returned no text (finishReason={cand.get('finishReason')})")
    return text


class GeminiHTTPError(RuntimeError):
    def __init__(self, code: int, detail: str):
        super().__init__(f"gemini HTTP {code}: {detail}")
        self.code = code


def _tls_context():
    """Verified TLS context. python.org builds ship without a CA bundle, so use certifi
    or the macOS system bundle."""
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        mac = Path("/etc/ssl/cert.pem")
        return ssl.create_default_context(cafile=str(mac) if mac.exists() else None)


def _http_post_json(url: str, body: dict, headers: dict, timeout: float) -> dict:
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_tls_context()) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read()).get("error", {}).get("message", "")[:300]
        except Exception:
            detail = ""
        raise GeminiHTTPError(e.code, detail) from None


def solve_gemini(jpeg: bytes, model: str = GEMINI_MODEL, retries: int = 2, timeout: float = 90,
                 post=_http_post_json, sleep=time.sleep) -> str:
    """REST generateContent. Retries 429/5xx briefly (free tier is rate limited)."""
    key = get_key("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY not found in env or Keychain")
    url, body = gemini_request(jpeg, model)
    attempt = 0
    while True:
        try:
            return gemini_text(post(url, body, {"x-goog-api-key": key}, timeout))
        except GeminiHTTPError as e:
            thinking = body["generationConfig"]["thinkingConfig"]
            if (e.code == 400 and "thinking level" in str(e).lower()
                    and thinking.get("thinkingLevel") == "minimal"):
                # Some models (e.g. gemini-3.8-flash) reject "minimal"; "low" is the next step up.
                thinking["thinkingLevel"] = "low"
                continue
            if attempt == retries or not (e.code == 429 or e.code >= 500):
                raise
            attempt += 1
            sleep(2.0 * attempt)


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
    "derivative": "1) f(x)=3x^2 sin(x)\n2) Product rule: d/dx(u*v)=u*dv+v*du\n3) u=3x^2, du=6x\n4) v=sin(x), dv=cos(x)\nANS: df/dx=6x sin(x)+3x^2 cos(x)\nY1=6Xsin(X)+3X^2cos(X)",
    "integral": "1) int(2x+1,x,0,3)\n2) Antiderivative: x^2+x\n3) (9+3)-(0+0)\nANS: 12",
    "kinematics": "1) u=0, a=9.8 m/s^2, t=3 s\n2) s=ut+(1/2)at^2\n3) s=0+0.5*9.8*9\nANS: s=44.1 m",
}


def solve_mock(jpeg: bytes, hint: str = "") -> str:
    for k, v in MOCK_ANSWERS.items():
        if k in hint:
            return v
    return MOCK_ANSWERS["quadratic"]


def available_provider() -> str:
    if get_key("GEMINI_API_KEY"):
        return "gemini"
    if get_key("ANTHROPIC_API_KEY"):
        return "anthropic"
    if get_key("OPENAI_API_KEY"):
        return "openai"
    if shutil.which("claude"):
        return "claude-cli"
    raise RuntimeError("No model available. Set GEMINI_API_KEY, ANTHROPIC_API_KEY or OPENAI_API_KEY, "
                       "or install the claude command.")


def solve(jpeg: bytes, provider: str = "auto", hint: str = "", **kw) -> Result:
    if provider == "auto":
        provider = available_provider()
    t0 = time.perf_counter()
    if provider == "gemini":
        model = kw.get("model") or GEMINI_MODEL
        text = solve_gemini(jpeg, model=model)
    elif provider == "anthropic":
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
