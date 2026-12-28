"""Gemini provider: request building, response parsing, retries. No network."""
import base64
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from calcvision import vision  # noqa: E402

JPEG = b"\xff\xd8\xff\xe0fake-jpeg\xff\xd9"
FAKE_KEY = "test-key-not-real"


@pytest.fixture
def key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_KEY)


def ok_response(text="1) x=2\nANS: x=2"):
    return {"candidates": [{"content": {"role": "model", "parts": [{"text": text}]},
                            "finishReason": "STOP"}]}


def test_request_shape():
    url, body = vision.gemini_request(JPEG, "gemini-3.5-flash")
    assert url == ("https://generativelanguage.googleapis.com/v1beta/models/"
                   "gemini-3.5-flash:generateContent")
    assert "key=" not in url
    assert body["systemInstruction"]["parts"][0]["text"] == vision.SYSTEM_PROMPT
    parts = body["contents"][0]["parts"]
    assert body["contents"][0]["role"] == "user"
    assert parts[0]["inline_data"]["mime_type"] == "image/jpeg"
    assert base64.b64decode(parts[0]["inline_data"]["data"]) == JPEG
    assert parts[1]["text"] == vision.USER_PROMPT
    gc = body["generationConfig"]
    assert gc["temperature"] <= 0.3
    assert 256 <= gc["maxOutputTokens"] <= 4096


def test_thinking_config_per_family():
    assert vision.gemini_thinking_config("gemini-2.5-flash") == {"thinkingBudget": 0}
    assert vision.gemini_thinking_config("gemini-3.5-flash") == {"thinkingLevel": "minimal"}
    assert vision.gemini_thinking_config("gemini-flash-latest") == {"thinkingLevel": "minimal"}


def test_default_model_is_current_flash():
    assert vision.GEMINI_MODEL.startswith("gemini-") and "flash" in vision.GEMINI_MODEL


def test_parse_joins_parts_and_skips_thoughts():
    resp = {"candidates": [{"content": {"parts": [
        {"text": "thinking...", "thought": True},
        {"text": "1) a\n"}, {"text": "ANS: 12"}]}, "finishReason": "STOP"}]}
    assert vision.gemini_text(resp) == "1) a\nANS: 12"


@pytest.mark.parametrize("resp", [
    {"promptFeedback": {"blockReason": "SAFETY"}},
    {"candidates": []},
    {"candidates": [{"finishReason": "SAFETY"}]},
])
def test_parse_blocked_gives_refusal_text(resp):
    assert vision.gemini_text(resp) == vision.REFUSAL_TEXT


def test_parse_empty_max_tokens_raises():
    with pytest.raises(RuntimeError, match="MAX_TOKENS"):
        vision.gemini_text({"candidates": [{"content": {"parts": []}, "finishReason": "MAX_TOKENS"}]})


def test_solve_sends_key_in_header_only(key):
    seen = {}

    def post(url, body, headers, timeout):
        seen.update(url=url, headers=headers, body=body)
        return ok_response()

    assert vision.solve_gemini(JPEG, "gemini-3.5-flash", post=post) == "1) x=2\nANS: x=2"
    assert seen["headers"] == {"x-goog-api-key": FAKE_KEY}
    assert FAKE_KEY not in seen["url"]
    assert FAKE_KEY not in str(seen["body"])


@pytest.mark.parametrize("code", [429, 500, 503])
def test_retries_transient_errors(key, code):
    calls, sleeps = [], []

    def post(url, body, headers, timeout):
        calls.append(1)
        if len(calls) < 3:
            raise vision.GeminiHTTPError(code, "busy")
        return ok_response("ANS: 12")

    assert vision.solve_gemini(JPEG, post=post, sleep=sleeps.append) == "ANS: 12"
    assert len(calls) == 3 and len(sleeps) == 2 and all(s <= 5 for s in sleeps)


def test_gives_up_after_retries(key):
    def post(url, body, headers, timeout):
        raise vision.GeminiHTTPError(429, "quota")

    with pytest.raises(vision.GeminiHTTPError):
        vision.solve_gemini(JPEG, retries=2, post=post, sleep=lambda s: None)


def test_no_retry_on_client_error(key):
    calls = []

    def post(url, body, headers, timeout):
        calls.append(1)
        raise vision.GeminiHTTPError(400, "bad request")

    with pytest.raises(vision.GeminiHTTPError):
        vision.solve_gemini(JPEG, post=post, sleep=lambda s: None)
    assert len(calls) == 1


def test_minimal_thinking_rejected_falls_back_to_low(key):
    levels = []

    def post(url, body, headers, timeout):
        level = body["generationConfig"]["thinkingConfig"]["thinkingLevel"]
        levels.append(level)
        if level == "minimal":
            raise vision.GeminiHTTPError(400, "Thinking level MINIMAL is not supported for this model.")
        return ok_response("ANS: 12")

    assert vision.solve_gemini(JPEG, "gemini-3.8-flash", post=post, sleep=lambda s: None) == "ANS: 12"
    assert levels == ["minimal", "low"]


def test_missing_key_errors(monkeypatch):
    monkeypatch.setattr(vision, "get_key", lambda name: None)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        vision.solve_gemini(JPEG, post=lambda *a: ok_response())


def test_auto_prefers_gemini(monkeypatch):
    monkeypatch.setattr(vision, "get_key", lambda name: "x")
    assert vision.available_provider() == "gemini"
    monkeypatch.setattr(vision, "get_key", lambda name: None if name == "GEMINI_API_KEY" else "x")
    assert vision.available_provider() == "anthropic"


def test_no_provider_raises_instead_of_mocking(monkeypatch):
    monkeypatch.setattr(vision, "get_key", lambda name: None)
    monkeypatch.setattr(vision.shutil, "which", lambda name: None)
    with pytest.raises(RuntimeError, match="No model available"):
        vision.available_provider()
    assert vision.solve(JPEG, provider="mock").provider == "mock"


def test_solve_dispatch_and_model_override(monkeypatch):
    got = {}
    monkeypatch.setattr(vision, "solve_gemini",
                        lambda jpeg, model: got.setdefault("model", model) and "ANS: 1")
    r = vision.solve(JPEG, provider="gemini", model="gemini-3.8-flash")
    assert (r.provider, r.model, got["model"]) == ("gemini", "gemini-3.8-flash", "gemini-3.8-flash")
    r = vision.solve(JPEG, provider="gemini")
    assert r.model == vision.GEMINI_MODEL
