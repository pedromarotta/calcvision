"""Simulated TI link (DBUS) layer, byte-compatible with ArTICL's CBL2 class.

Packet: [endpoint][command][len lo][len hi] + data + [sum lo][sum hi]
(data and checksum only for VAR/DATA/RTS/REQ). Checksum = sum(data) & 0xFFFF.

Exchanges (calculator side drives both):
  Send(L)  calc: RTS(hdr) -> dev: ACK, CTS -> calc: ACK, DATA -> dev: ACK
           calc: EOT -> dev: ACK                       (dev hands list to app)
  Get(L)   calc: REQ(hdr) -> dev: ACK, VAR(hdr) -> calc: ACK, CTS
           dev: ACK, DATA -> calc: ACK                 (app supplied the list)

Reals use the TI-82/83/84 9-byte layout ArTICL calls REAL_82:
  [sign][0x80+exp][7 bytes BCD, 14 digits, d1.d2d3...]
and lists are [count lo][count hi] + n reals.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

# Endpoints / commands (ArTICL TICL.h)
CALC82, CBL82 = 0x82, 0x12
VAR, CTS, DATA, ACK, ERR, EOT, REQ, RTS = 0x06, 0x09, 0x15, 0x56, 0x5A, 0x92, 0xA2, 0xC9
HAS_DATA = {VAR, DATA, RTS, REQ}
VAR_RLIST = 0x01
VAR_STRING = 0x04
REAL_SIZE = 9


class LinkError(Exception):
    pass


# ---------------------------------------------------------------- TI reals
def int_to_real(n: int) -> bytes:
    """Non-negative or negative integer (|n| < 10^14) -> 9-byte TI real."""
    sign = 0x80 if n < 0 else 0x00
    n = abs(int(n))
    if n == 0:
        return bytes([0x00, 0x80] + [0] * 7)
    digits = str(n)
    if len(digits) > 14:
        raise ValueError("TI reals hold 14 digits")
    exp = len(digits) - 1
    digits = digits.ljust(14, "0")
    mant = bytes(int(digits[i]) << 4 | int(digits[i + 1]) for i in range(0, 14, 2))
    return bytes([sign, 0x80 + exp]) + mant


def real_to_int(b: bytes) -> int:
    exp = b[1] - 0x80
    digits = "".join(f"{x >> 4}{x & 15}" for x in b[2:9])
    if exp < 0:
        return 0
    v = int(digits[:exp + 1])
    return -v if b[0] & 0x80 else v


def list_to_bytes(vals: list[int]) -> bytes:
    n = len(vals)
    return bytes([n & 0xFF, n >> 8]) + b"".join(int_to_real(v) for v in vals)


def bytes_to_list(b: bytes) -> list[int]:
    n = b[0] | b[1] << 8
    if len(b) != 2 + n * REAL_SIZE:
        raise LinkError("list length mismatch")
    return [real_to_int(b[2 + i * REAL_SIZE: 2 + (i + 1) * REAL_SIZE]) for i in range(n)]


def var_header(size: int, vtype: int = VAR_RLIST) -> bytes:
    """11-byte variable header: size word, type, name (L1 = 5D 00, Str1 = AA 00)."""
    name = 0x5D if vtype == VAR_RLIST else 0xAA
    return bytes([size & 0xFF, size >> 8, vtype, name, 0x00] + [0] * 6)


def string_to_bytes(tokens: bytes) -> bytes:
    return bytes([len(tokens) & 0xFF, len(tokens) >> 8]) + tokens


def bytes_to_string(b: bytes) -> bytes:
    n = b[0] | b[1] << 8
    if len(b) != 2 + n:
        raise LinkError("string length mismatch")
    return b[2:]


# ---------------------------------------------------------------- packets
def packet(ep: int, cmd: int, data: bytes = b"") -> bytes:
    if cmd in HAS_DATA:
        ck = sum(data) & 0xFFFF
        return bytes([ep, cmd, len(data) & 0xFF, len(data) >> 8]) + data + bytes([ck & 0xFF, ck >> 8])
    return bytes([ep, cmd, 0, 0])


def parse_packet(buf: bytes) -> tuple[int, int, bytes, int]:
    """Parse one packet from buf -> (ep, cmd, data, consumed). Raises on bad checksum."""
    if len(buf) < 4:
        raise LinkError("short packet")
    ep, cmd, n = buf[0], buf[1], buf[2] | buf[3] << 8
    if cmd not in HAS_DATA:
        return ep, cmd, b"", 4
    if len(buf) < 4 + n + 2:
        raise LinkError("truncated packet")
    data = buf[4:4 + n]
    ck = buf[4 + n] | buf[5 + n] << 8
    if ck != sum(data) & 0xFFFF:
        raise LinkError("bad checksum")
    return ep, cmd, data, 6 + n


# ---------------------------------------------------------------- the wire
@dataclass
class Wire:
    """A 2-wire link with a throughput model and optional bit-error injection.

    bytes_per_s: effective ArTICL bit-banged throughput (calc-limited).
    per_packet_s: turnaround per packet (OS/handshake overhead).
    """
    bytes_per_s: float = 1200.0
    per_packet_s: float = 0.004
    bit_error_rate: float = 0.0
    rng: random.Random = field(default_factory=lambda: random.Random(1))
    clock: float = 0.0
    bytes_moved: int = 0
    log: list = field(default_factory=list)

    def transmit(self, pkt: bytes, who: str) -> bytes:
        out = bytearray(pkt)
        if self.bit_error_rate:
            for i in range(len(out)):
                for bit in range(8):
                    if self.rng.random() < self.bit_error_rate:
                        out[i] ^= 1 << bit
        self.clock += len(pkt) / self.bytes_per_s + self.per_packet_s
        self.bytes_moved += len(pkt)
        self.log.append((who, pkt[1], len(pkt)))
        return bytes(out)


# ---------------------------------------------------------------- device side
class CBL2Device:
    """Mirror of ArTICL CBL2::eventLoopTick with the two app callbacks.

    on_receive(list[int]) is called after the calculator's Send(.
    on_request(vtype) -> list[int] | bytes supplies the variable for the
    calculator's Get( (a real list for Get(L1), token bytes for Get(Str1)).
    """

    def __init__(self, on_receive, on_request, ep: int = CBL82):
        self.on_receive = on_receive
        self.on_request = on_request
        self.ep = ep
        self.pending: bytes = b""

    def handle(self, raw: bytes) -> list[bytes]:
        try:
            _, cmd, data, _ = parse_packet(raw)
        except LinkError:
            return [packet(self.ep, ERR)]
        if cmd == RTS:
            return [packet(self.ep, ACK), packet(self.ep, CTS)]
        if cmd == DATA:
            self.on_receive(bytes_to_list(data))
            return [packet(self.ep, ACK)]
        if cmd == EOT:
            return [packet(self.ep, ACK)]
        if cmd == REQ:
            vtype = data[2]
            val = self.on_request(vtype)
            if vtype == VAR_STRING:
                self.pending = string_to_bytes(val)
            else:
                self.pending = list_to_bytes(val)
            return [packet(self.ep, ACK), packet(self.ep, VAR, var_header(len(self.pending), vtype))]
        if cmd == CTS:
            return [packet(self.ep, ACK), packet(self.ep, DATA, self.pending)]
        return []  # ACKs dropped on the floor, like ArTICL


# ---------------------------------------------------------------- calc side
class CalcLink:
    """What the TI OS does for Send( and Get( against a CBL2."""

    def __init__(self, wire: Wire, device: CBL2Device, ep: int = CALC82):
        self.wire, self.dev, self.ep = wire, device, ep

    def _roundtrip(self, pkt: bytes) -> list[bytes]:
        replies = self.dev.handle(self.wire.transmit(pkt, "calc"))
        return [self.wire.transmit(r, "dev") for r in replies]

    @staticmethod
    def _expect(raw: bytes, cmd: int) -> bytes:
        _, got, data, _ = parse_packet(raw)
        if got != cmd:
            raise LinkError(f"expected 0x{cmd:02X}, got 0x{got:02X}")
        return data

    def send_list(self, vals: list[int]) -> None:
        body = list_to_bytes(vals)
        r = self._roundtrip(packet(self.ep, RTS, var_header(len(body))))
        self._expect(r[0], ACK)
        self._expect(r[1], CTS)
        self._roundtrip(packet(self.ep, ACK))
        r = self._roundtrip(packet(self.ep, DATA, body))
        self._expect(r[0], ACK)
        r = self._roundtrip(packet(self.ep, EOT))
        self._expect(r[0], ACK)

    def get_list(self) -> list[int]:
        return bytes_to_list(self._get(VAR_RLIST))

    def get_string(self) -> bytes:
        return bytes_to_string(self._get(VAR_STRING))

    def _get(self, vtype: int) -> bytes:
        r = self._roundtrip(packet(self.ep, REQ, var_header(0, vtype)))
        self._expect(r[0], ACK)
        self._expect(r[1], VAR)
        self._roundtrip(packet(self.ep, ACK))
        r = self._roundtrip(packet(self.ep, CTS))
        self._expect(r[0], ACK)
        body = self._expect(r[1], DATA)
        self._roundtrip(packet(self.ep, ACK))
        return body
