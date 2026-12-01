"""CalcVision application protocol (full spec: docs/protocol.md).

The calculator always drives. Each exchange is:
    Send(L1)      command list            calc -> ESP32
    Get(L1)       status list {T,A,B,N}   ESP32 -> calc
    Get(Str1)     only if N>0: N tokens   ESP32 -> calc

Commands (calc -> ESP32):
    {1, W, H}  SNAP   take a photo and solve; W chars/line, H lines/page
    {2, P}     PAGE   select page P (1-based)
    {4}        PLOT   select the Y1 expression
    {9}        BYE    forget the current answer

Status {T, A, B, N} (ESP32 -> calc):
    10 BUSY   A=stage (1 photo, 2 upload, 3 thinking, 4 formatting)  B=seconds
    11 PAGE   A=page  B=total pages  N=string length (=W*lines on page)
    12 ERROR  N=message length
    13 PLOT   A=1 if a graph exists  N=expression length
    14 IDLE   nothing solved yet
The calculator checks length(Str1)=N and repeats the exchange (max 3) if not.
The TI link layer underneath already checksums and ACKs every packet.
"""
from __future__ import annotations

from dataclasses import dataclass, field

SNAP, PAGE_REQ, PLOT_REQ, BYE = 1, 2, 4, 9
BUSY, PAGE, ERROR, PLOT, IDLE = 10, 11, 12, 13, 14
STAGES = {1: "TAKING PHOTO", 2: "UPLOADING", 3: "THINKING", 4: "FORMATTING"}


@dataclass
class Status:
    type: int
    a: int = 0
    b: int = 0
    n: int = 0

    def to_list(self) -> list[int]:
        return [self.type, self.a, self.b, self.n]

    @classmethod
    def from_list(cls, vals: list[int]) -> "Status":
        if len(vals) != 4:
            raise ValueError("status must have 4 elements")
        return cls(*[int(v) for v in vals])


@dataclass
class Job:
    """What the ESP32 keeps for the current answer."""
    stage: int = 0              # 0 idle, 1..4 busy, 5 done, -1 error
    started: float = 0.0
    width: int = 22
    pages: list[list[str]] = field(default_factory=list)
    plot: str | None = None
    error: str = ""
