"""One villa's raw material for lines4.py in one file: soft marks of every scan, the strict plan, the version 3 plan, and (for scoring only) the true walls. Simulated.
Usage: VILLA=G112 HARD=1 PYTHONPATH=sim:sim/lab python lines4_cache.py <street maps> <strict> <soft> <out folder>"""
import sys, os, json
import numpy as np, lines as L
P, A, V, H = L.P, L.A, L.H.V, L.H; fr, st, so, out = sys.argv[1:5]; v = os.environ["VILLA"]
D0 = H.plan(fr, st, 0); D3 = L.plan(fr, st, so, 300.0, 0); q = dict(x0=D0["x"], y0=D0["y"], x3=D3["x"], y3=D3["y"])
for s in ("west", "east", "back", "westfoot", "eastfoot", "backfoot", "westlow", "eastlow", "backlow", "boom", "frontfoot"):
    f = f"{so}/spray_{v}_h_{s}_cf0.3_rep.bin"
    if os.path.exists(f):
        d = np.fromfile(f, np.float32).reshape(-1, 5); w = A.W if s[:4] in ("back", "boom", "fron") else A.DEPTH; q["m_" + s] = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .2), :4]
T = {a: [[float(at), [[float(p), float(r)] for p, r in sp]] for _, at, sp in P.truth(a)] for a in "xy"}
obj = [[o["name"], [float(b) for b in o["box"]], o["mat"]] for o in V.FURNITURE]; up = [[w["name"], w["axis"], float(w["at"])] for w in V.WALLS if w["name"].startswith("f_")]
np.savez_compressed(f"{out}/{v}.npz", meta=json.dumps(dict(villa=v, W=float(A.W), DEPTH=float(A.DEPTH), DIST=float(A.DIST), WALL_DY=float(L.WALL_DY), C=float(P.C), GAP=float(P.GAP), EXT_T=float(V.EXT_T), T=T, obj=obj, up=up, damp=float(V.HARD_INFO["damp_db"]), name_ok=1, GAPS={k: float(g) for k, g in V.GAPS.items()})), **q)
