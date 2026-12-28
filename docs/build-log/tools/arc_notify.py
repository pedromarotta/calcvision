#!/usr/bin/env python3
"""Deliver the Codex BOM result once: prints it when the run finished, else NO_REPLY."""
import os, subprocess
OUT = os.path.expanduser("~/Documents/github/calcvision/tools/out")
done, sent = os.path.join(OUT, "arc_done"), os.path.join(OUT, "arc_sent")
running = subprocess.run(["pgrep", "-f", "codex exec"], capture_output=True).returncode == 0
if not os.path.exists(done) and not running and not os.path.exists(sent):
    open(done, "w").write("killed")
if not os.path.exists(done) or os.path.exists(sent):
    print("NO_REPLY")
else:
    code = open(done).read().strip()
    summ = os.path.join(OUT, "arc_summary.txt")
    text = open(summ).read().strip() if os.path.exists(summ) else ""
    if code != "0" or not text:
        log = open(os.path.join(OUT, "arc_log.txt")).read()[-800:]
        print(f"La investigación del kit argentino y plan C con Codex falló (código {code}). Últimas líneas del log:\n{log}")
    else:
        print(text + "\n\n(Hecho con Codex. Detalle completo en ~/Documents/github/calcvision/docs/kit_argentina_plan_c.md)")
    open(sent, "w").write("1")
