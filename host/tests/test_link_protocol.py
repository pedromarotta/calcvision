import random

import pytest

from calcvision import charset, link as L, protocol as P, sim
from calcvision.vision import Result


@pytest.mark.parametrize("n", [0, 1, 7, 42, 999999999999, 10**13 + 7, -55])
def test_ti_real_roundtrip(n):
    b = L.int_to_real(n)
    assert len(b) == 9
    assert L.real_to_int(b) == n


def test_ti_real_layout():
    # 42 = 4.2E1 -> exp byte 0x81, mantissa 42 00 00...
    assert L.int_to_real(42).hex() == "008142000000000000"


def test_list_and_string_roundtrip():
    vals = [1, 22, 8, 0, 123456]
    assert L.bytes_to_list(L.list_to_bytes(vals)) == vals
    s = charset.encode_page(["HELLO"], 8)
    assert L.bytes_to_string(L.string_to_bytes(s)) == s


def test_packet_checksum_detects_corruption():
    pkt = bytearray(L.packet(L.CALC82, L.DATA, b"\x01\x02\x03"))
    assert L.parse_packet(bytes(pkt))[2] == b"\x01\x02\x03"
    pkt[5] ^= 0x10
    with pytest.raises(L.LinkError):
        L.parse_packet(bytes(pkt))


def _echo_link(wire=None):
    got = {}
    dev = L.CBL2Device(lambda v: got.setdefault("rx", v),
                       lambda t: b"\x41\x42" if t == L.VAR_STRING else [9, 8, 7])
    return L.CalcLink(wire or L.Wire(), dev), got


def test_send_and_get_exchanges():
    calc, got = _echo_link()
    calc.send_list([1, 22, 8])
    assert got["rx"] == [1, 22, 8]
    assert calc.get_list() == [9, 8, 7]
    assert calc.get_string() == b"AB"


def test_wire_errors_surface_as_link_errors():
    wire = L.Wire(bit_error_rate=0.02, rng=random.Random(3))
    calc, _ = _echo_link(wire)
    with pytest.raises(L.LinkError):
        for _ in range(20):
            calc.send_list([1, 2, 3])


def _mock_solver(text):
    return lambda jpeg: Result(text, "mock", "mock", 0.0, len(jpeg))


LONG = "\n".join(f"{i}) step number {i} of the worked solution" for i in range(1, 13)) + \
    "\nANS: x=2 or x=3\nY1=x^2-5x+6"


def _run(keys, model="ti84plus", wire=None, text=LONG, **kw):
    frames = []
    esp, calc, wire = sim.build(lambda: b"jpeg", _mock_solver(text), wire=wire,
                                model=model, out=frames.append, threaded=False, poll_s=0)
    for k, v in kw.items():
        setattr(esp, k, v)
    calc.run(iter(keys))
    return esp, calc, wire, frames


def test_mock_end_to_end_pages_and_plot():
    esp, calc, wire, frames = _run(["ENTER", "RIGHT", "RIGHT", "LEFT", "GRAPH", "CLEAR"])
    pages = esp.job.pages
    assert len(pages) >= 3
    shown = "\n".join(frames)
    assert "AI TUTOR" in shown
    assert "1/%d" % len(pages) in shown and "3/%d" % len(pages) in shown
    assert "Y1=X^2-5X+6" in shown
    assert calc.stats["retries"] == 0
    assert wire.bytes_moved > 0 and wire.clock > 0


@pytest.mark.parametrize("model", list(sim.MODELS))
def test_every_line_fits_the_model(model):
    esp, calc, _, frames = _run(["ENTER"] + ["RIGHT"] * 5 + ["CLEAR"], model=model)
    w = sim.MODELS[model]["width"]
    for page in esp.job.pages:
        assert len(page) <= sim.MODELS[model]["lines"]
        assert all(len(ln) <= w for ln in page)


def test_app_level_corruption_is_retried():
    esp, calc, _, frames = _run(["ENTER", "RIGHT", "CLEAR"], corrupt_next=2)
    assert calc.stats["retries"] == 2
    assert "2/" in "\n".join(frames)


def test_persistent_corruption_gives_up():
    with pytest.raises(L.LinkError):
        _run(["ENTER", "CLEAR"], corrupt_next=99)


def test_noisy_wire_still_delivers_with_retries():
    wire = L.Wire(bit_error_rate=0.00005, rng=random.Random(11))
    esp, calc, wire, frames = _run(["ENTER", "RIGHT", "CLEAR"], wire=wire)
    assert "AI TUTOR" in frames[-1]


def test_busy_then_ready_with_threaded_worker():
    import threading
    gate = threading.Event()

    def slow(jpeg):
        gate.wait(2)
        return Result("ANS: 12", "mock", "mock", 0.1, 4)

    frames = []
    esp, calc, _ = sim.build(lambda: b"jpeg", slow, out=frames.append, threaded=True, poll_s=0.01)
    threading.Timer(0.1, gate.set).start()
    calc.run(iter(["ENTER", "CLEAR"]))
    text = "\n".join(frames)
    assert "THINKING..." in text and "ANS: 12" in text
    assert calc.stats["polls"] >= 1


def test_error_is_shown():
    def boom(jpeg):
        raise TimeoutError("wifi")
    frames = []
    esp, calc, _ = sim.build(lambda: b"j", boom, out=frames.append, threaded=False)
    calc.run(iter(["ENTER", "CLEAR"]))
    assert "ERROR TIMEOUTERROR" in frames[-1].upper()


def test_http_error_shows_status_code():
    from calcvision.vision import GeminiHTTPError

    def rate_limited(jpeg):
        raise GeminiHTTPError(429, "quota")
    frames = []
    esp, calc, _ = sim.build(lambda: b"j", rate_limited, out=frames.append, threaded=False)
    calc.run(iter(["ENTER", "CLEAR"]))
    assert "ERROR HTTP 429" in frames[-1].upper()


def test_last_answer_key_and_idle():
    frames = []
    esp, calc, _ = sim.build(lambda: b"j", _mock_solver("ANS: 1"), out=frames.append, threaded=False)
    calc.run(iter(["0", "CLEAR"]))
    assert "NO ANSWER YET" in frames[-1]


def test_status_list_shape():
    st = P.Status(P.PAGE, 1, 3, 176)
    assert P.Status.from_list(st.to_list()) == st
    with pytest.raises(ValueError):
        P.Status.from_list([1, 2])
