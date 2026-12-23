"""Bee round 3: the stored numbers and sums behind rows settled on 2026-12-23. One line per row: kill line, result. Reads stored text files only."""
import re
txt = open("docs/debate/agents/bee/vote20.txt").read()
h = dict(re.findall(r"(G50\d) front,.*?\n(?:.*\n)*?.*weight of radar[^:]*?:(.*)", txt))
for v in ("G504", "G505"):
    w = dict(x.split(":") for x in h[v].replace(" ", "").split(","))
    print(f"P7.7.14 {v}: habit only {w['0.00']}, half and half {w['0.50']}, echo only {w['1.00']} m right of 10 m | kill: echo adds nothing over habit on a house -> {'killed' if float(w['0.50']) <= float(w['0.00']) else 'passed'}")
print(f"P7.2.9 parallel walls 0.25 m apart / depth cell {299792458 / (2 * 3.2e9) * 100:.1f} cm = {25 / (299792458 / (2 * 3.2e9) * 100):.1f} cells | kill: under 2 cells merge -> passed, cells are not the limit")
for v in ("G501", "G504", "G505"):
    up = [l for l in open(f"docs/debate/claude_unseen_{v}_front.txt") if "upstairs:" in l][0]
    print(f"P7.2.9 P7.8.5 {v} upstairs shown: {up.split(', ')[-1].strip()}")
print("P7.8.3 walker behind one inner wall heard in at most about 6 looks in 100 (crow P9.7.9, calculated) | kill: under half the looks -> killed")
