"""The TI-BASIC program tokenizes, round-trips, fits the screen, and speaks the protocol."""
import re
import sys
from pathlib import Path

from calcvision import sim

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "calculator"))
import build_8xp  # noqa: E402

SRC = (ROOT / "calculator" / "AITUTOR.tib").read_text()


def test_tokenizes_and_roundtrips(tmp_path):
    prog = build_8xp.build(out=tmp_path / "AITUTOR.8xp")
    assert prog.name == "AITUTOR"
    assert 500 < len(prog.data) < 4000
    back = prog.string().replace("→", "->").replace("L₁", "L1").replace("≥", ">=") \
        .replace("≠", "!=").replace("Y₁", "{Y1}").replace("…", "...").replace("▶", ">").replace("►", ">")
    norm = lambda s: [ln.rstrip() for ln in s.strip().splitlines()]  # noqa: E731
    assert norm(back) == norm(SRC)
    assert (tmp_path / "AITUTOR.8xp").read_bytes()[:8] == b"**TI83F*"


def test_home_screen_strings_fit_16_columns():
    for line in SRC.splitlines():
        if line.startswith("Disp "):
            for s in re.findall(r'"([^"]*)"', line):
                assert len(s) <= 16, s


def test_graph_text_fits():
    for s in re.findall(r'Text\(\d+,\d+,"([^"]*)"', SRC):
        assert len(s) <= 22, s


def test_matches_simulator_geometry():
    g = sim.MODELS["ti84plus"]
    assert f"{g['width']}->W" in SRC and f"{g['lines']}->H" in SRC


def test_protocol_commands_used():
    for frag in ["Send({1,W,H})", "Send({C,P})", "Get(L1)", "Get(Str1)", "2->C", "4->C"]:
        assert frag in SRC
    for code in ["Y=10", "Y=11", "Y=12", "Y=13", "Y=14"]:
        assert code in SRC


def test_openly_labelled():
    assert "AI TUTOR" in SRC and "NOT FOR EXAMS" in SRC
