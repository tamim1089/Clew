"""Tuning only (villas G41 to G60): which marks of the side and back scans to draw. A line is kept if two height pairs confirm it over L2 m, or if one pair alone shows it over L1 m. Simulated.
Usage: VILLA=G41 HARD=1 python rule_tune.py      one JSON line {side: {rule: [shown, true, false, marks]}}"""
import os, json, itertools
os.environ["THIN"] = "deep"
import numpy as np, many_looks as M, plan4 as P
A = P.A; S = os.environ.get("MAPS_SIDES", "data/colab_sides"); out = {}


def rule(L, l2, l1, b):
    p = [M.fuse(L, 2, l2)[:, :2]] + ([M.fuse(L, 1, l1)[:, :2]] if l1 else []); d = np.concatenate(p); d = np.unique(np.round(d, 3), axis=0); return P.bounces(d) if b else d


for s in ("west", "east", "back"):
    L = P.side_marks(S, s)
    if L is None: continue
    far = A.DEPTH if s == "back" else A.W; ax = "x" if s == "back" else "y"; end = A.W if s == "back" else A.DEPTH; out[s] = {}
    for l2, l1, b in itertools.product((1.0, 1.5), (0, 2.0, 3.0, 4.0), (0, 1)):
        d = rule(L, l2, l1, b); d = d[(d[:, 0] > .05) & (d[:, 0] < end - .05) & (d[:, 1] > .35) & (d[:, 1] < far - .35)]; out[s][f"{l2},{l1},b{b}"] = P.score(P.along(s, d), ax)[:4]
print(json.dumps(dict(villa=os.environ["VILLA"], R=out)))
