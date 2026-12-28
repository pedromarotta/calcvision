#!/usr/bin/env python3
"""Deliver the Codex BOM result once: prints it when the run finished, else NO_REPLY."""
import os
OUT = os.path.expanduser("~/Documents/github/calcvision/tools/out")
done, sent = os.path.join(OUT, "bom_done"), os.path.join(OUT, "bom_sent")
if not os.path.exists(done) or os.path.exists(sent):
    print("NO_REPLY")
else:
    code = open(done).read().strip()
    summ = os.path.join(OUT, "bom_summary.txt")
    text = open(summ).read().strip() if os.path.exists(summ) else ""
    if code != "0" or not text:
        log = open(os.path.join(OUT, "bom_log.txt")).read()[-800:]
        print(f"La comparación con Codex falló (código {code}). Últimas líneas del log:\n{log}")
    else:
        print(text + "\n\n(Hecho con Codex. Detalle completo en ~/Documents/github/calcvision/docs/bom.md)")
    open(sent, "w").write("1")
