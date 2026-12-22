"""Version 5 walls (lines4b.py: version 4 settings and background, src 1.5, dense 1) of villas from their files (lines4_cache.py first), with the frozen settings and background. Simulated.
Usage: PYTHONPATH=sim:sim/lab python lines4b_run.py <out folder> G47 G48 ...     writes <out>/<villa>.json: walls {axis: [[at, from, to, marks], ...]} in house metres, and the score of version 3 and 4 next to it"""
import sys, os, json
import numpy as np, lines4b as Q
D = Q.ROOT + "/results/oneside/around/v4"
o = json.load(open(D + "/settings.json")); o["p1"] = tuple(o["p1"]); o.update(src=1.5, dense=1); tab = {}
with np.load(D + "/background4.npz") as z:
    for k in z.files: s, a = k.split(); tab.setdefault(s, {})[float(a)] = z[k]
for v in sys.argv[2:]:
    V = Q.Villa(v); R = Q.final(V, tab, o); R3 = {a: Q.Y.runs(V.D3[a]) for a in "xy"}; s = lambda r: [round(float(q), 2) for q in Q.Y.score(r, V.T)]
    json.dump(dict(status="simulated", villa=v, W=V.W, DEPTH=V.DEPTH, damp=V.m["damp"], scans=sorted(V.G), heights={k: sorted(g) for k, g in V.G.items()}, walls={a: [[round(float(q), 3) for q in r] for r in R[a]] for a in "xy"}, score="metres shown, real, drawn, drawn wrong", v5=s(R), v3=s(R3), v3_tidy=s(Q.Y.tidy(R3, V.W, V.DEPTH)[0])), open(f"{sys.argv[1]}/{v}.json", "w")); print(v, "written", flush=True)
