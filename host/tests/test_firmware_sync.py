"""Generated firmware headers must match the shared sources (run gen_firmware_assets.py)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "host"))
import gen_firmware_assets as g  # noqa: E402

FW = ROOT / "firmware" / "esp32s3_calcvision"


def test_prompt_header_in_sync():
    assert (FW / "prompt.h").read_text() == g.prompt_h()


def test_ca_header_in_sync():
    assert (FW / "ca_roots.h").read_text() == g.ca_h()


def test_firmware_uses_same_model_and_protocol_codes():
    llm = (FW / "llm.cpp").read_text()
    ino = (FW / "esp32s3_calcvision.ino").read_text()
    from calcvision import protocol as P, vision
    assert f'"{vision.ANTHROPIC_MODEL}"' in llm
    assert f'GEMINI_DEFAULT_MODEL = "{vision.GEMINI_MODEL}"' in llm
    for name, val in [("R_BUSY", P.BUSY), ("R_PAGE", P.PAGE), ("R_ERROR", P.ERROR),
                      ("R_PLOT", P.PLOT), ("R_IDLE", P.IDLE), ("CMD_SNAP", P.SNAP),
                      ("CMD_PAGE", P.PAGE_REQ), ("CMD_PLOT", P.PLOT_REQ), ("CMD_BYE", P.BYE)]:
        assert f"{name} = {val}" in ino


def test_no_secrets_committed():
    assert not (FW / "secrets.h").exists() or "secrets.h" in (ROOT / ".gitignore").read_text()


def test_firmware_gemini_request_matches_harness():
    llm = (FW / "llm.cpp").read_text()
    from calcvision import vision
    assert vision.GEMINI_URL.split("{model}")[0] in llm
    assert f'\\"temperature\\":{vision.GEMINI_TEMPERATURE}' in llm
    assert f'\\"maxOutputTokens\\":{vision.GEMINI_MAX_TOKENS}' in llm
    assert '"x-goog-api-key"' in llm and "?key=" not in llm
    assert 'startsWith("gemini-2")' in llm and "thinkingBudget" in llm and "minimal" in llm


def test_gemini_is_default_firmware_provider():
    example = (FW / "secrets.h.example").read_text()
    ino = (FW / "esp32s3_calcvision.ino").read_text()
    assert "#define LLM_PROVIDER  2" in example
    assert "#define LLM_PROVIDER 2" in ino
