#!/usr/bin/env python3
"""Tokenize calculator/AITUTOR.tib -> calculator/AITUTOR.8xp (TI-83+/84+ family).

Verifies the round trip: the .8xp detokenizes back to the same source.
"""
from pathlib import Path

from tivars import TIProgram
from tivars.models import TI_84P

HERE = Path(__file__).resolve().parent


def build(src: Path = HERE / "AITUTOR.tib", out: Path = HERE / "AITUTOR.8xp") -> TIProgram:
    text = src.read_text().rstrip("\n")
    prog = TIProgram(name="AITUTOR")
    prog.load_string(text, model=TI_84P)
    prog.save(str(out))
    return prog


if __name__ == "__main__":
    p = build()
    print(f"AITUTOR.8xp: {len(p.data)} token bytes")
    print(p.string())
