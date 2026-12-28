"""USB bridge commands, with no calculator, network or key."""
import importlib.util
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[2] / "validation/usb/bridge.py"
spec = importlib.util.spec_from_file_location("usb_bridge", PATH)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


class Stop(Exception):
    """Breaks out of watch()'s endless loop."""


@pytest.fixture
def built(monkeypatch, tmp_path):
    exe = tmp_path / "tiusb"
    exe.touch()
    monkeypatch.setattr(bridge, "TIUSB", exe)
    monkeypatch.setattr(bridge.time, "sleep", lambda s: None)
    monkeypatch.setattr(bridge, "available_provider", lambda: "mock")


@pytest.mark.parametrize("cmd", [bridge.once, bridge.watch, bridge.install, bridge.demo])
def test_missing_binary_says_how_to_build(monkeypatch, tmp_path, cmd):
    monkeypatch.setattr(bridge, "TIUSB", tmp_path / "build" / "tiusb")
    with pytest.raises(RuntimeError, match="Run validation/usb/build.sh first"):
        cmd()


@pytest.mark.parametrize("live,ask", [(True, bridge.ask_live), (False, bridge.ask_mock)])
def test_watch_uses_the_model_it_was_asked_for(monkeypatch, built, live, ask):
    questions = iter([b"1", b"1", b"2"])
    got = []

    def answer(tokens, ask):
        got.append((tokens, ask))
        raise Stop

    monkeypatch.setattr(bridge, "read_question", lambda: next(questions))
    monkeypatch.setattr(bridge, "answer", answer)
    with pytest.raises(Stop):
        bridge.watch(live)
    assert got == [(b"2", ask)]


@pytest.mark.parametrize("error,polled,answered", [
    ("tiusb get Str7 /tmp/a/q.8xs failed (4): ERROR 0 variables named Str7", [b"1"], b"1"),
    ("tiusb get Str7 /tmp/a/q.8xs failed (1): ERROR no TI on USB", [b"OLD", b"OLD", b"1"], b"1"),
])
def test_watch_skips_only_a_question_that_was_already_there(monkeypatch, built, error, polled, answered):
    polls = iter([RuntimeError(error), *polled])
    got = []

    def read_question():
        q = next(polls)
        if isinstance(q, Exception):
            raise q
        return q

    def answer(tokens, ask):
        got.append(tokens)
        raise Stop

    monkeypatch.setattr(bridge, "read_question", read_question)
    monkeypatch.setattr(bridge, "answer", answer)
    with pytest.raises(Stop):
        bridge.watch()
    assert got == [answered]


def test_watch_retries_a_failed_write_without_asking_again(monkeypatch, built):
    questions = iter([b"1", b"2", b"2", b"2", b"3"])  # TI digit tokens are ASCII
    asked, puts = [], []

    def read_question():
        try:
            return next(questions)
        except StopIteration:
            raise Stop from None

    def tiusb(*args):
        puts.append(args[0])
        if len(puts) < 3:
            raise RuntimeError("TI busy")
        return "OK"

    monkeypatch.setattr(bridge, "read_question", read_question)
    monkeypatch.setattr(bridge, "ask_live", lambda q: asked.append(q) or "4")
    monkeypatch.setattr(bridge, "tiusb", tiusb)
    with pytest.raises(Stop):
        bridge.watch(live=True)
    assert asked == ["2", "3"]
    assert puts == ["put"] * 4


def test_watch_prints_each_waiting_reason_once(monkeypatch, built, capsys):
    errors = iter(["tiusb get Str7 /tmp/a/q.8xs failed (1): ERROR found 0",
                   "tiusb get Str7 /tmp/b/q.8xs failed (1): ERROR found 0",
                   "tiusb get Str7 /tmp/c/q.8xs failed (1): ERROR busy"])

    def read_question():
        try:
            raise RuntimeError(next(errors))
        except StopIteration:
            raise Stop from None

    monkeypatch.setattr(bridge, "read_question", read_question)
    with pytest.raises(Stop):
        bridge.watch()
    assert capsys.readouterr().out.splitlines() == [
        "waiting for the calculator: ERROR found 0", "waiting for the calculator: ERROR busy"]


def test_live_without_a_provider_never_touches_the_calculator(monkeypatch, built):
    def no_model():
        raise RuntimeError("No model available.")

    monkeypatch.setattr(bridge, "available_provider", no_model)
    monkeypatch.setattr(bridge, "tiusb", lambda *a: pytest.fail("calculator touched"))
    for cmd in (bridge.once, bridge.watch):
        with pytest.raises(RuntimeError, match="No model available"):
            cmd(live=True)
    with pytest.raises(RuntimeError, match="No model available"):
        bridge.ask_live("2+2")
