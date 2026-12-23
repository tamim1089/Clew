"""Why does the low band scan fail? Level against depth behind the house front, beside the true walls of each floor.
A look on a seen house: it explains, it changes no verdict. Usage: slot.sh python sim/lab/claude_lf_look.py <file> [limit]"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v3 as V
f, lim = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else -19.
q = V.R.load(f); g = q["gap"]; print(f.split("/")[-1], "gap garden wall to house front %.2f m" % g, "map", q["A0"].shape, "u", q["u"][[0, -1]], "v", q["v"][[0, -1]], "deep", q["deep"])
L = {}
for k, p in V.R.lines(q, "C", lim): L.setdefault(round(V.from_face(q, p) / .2) * .2, []).append(k)
W = {}
for w in q["W"]:
    d = V.from_face(q, w["at"]); W.setdefault(round(d / .2) * .2, []).append(("up" if w["z"][0] > 3 else "gf") + " %.1fm%s" % (w["b"] - w["a"], " %dd" % len(w["doors"]) if w["doors"] else ""))
print("depth  drawn m   walls standing there            note")
for d in sorted(set(L) | set(W)):
    note = " <- gap g" if abs(d - g) <= .4 else " <- 2g" if abs(d - 2 * g) <= .4 else ""
    print("%5.1f  %5.1f    %-34s%s" % (d, .1 * len(L.get(d, [])), ", ".join(W.get(d, [])), note))
