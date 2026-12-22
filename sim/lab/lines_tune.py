"""Settings of lines.py on the practice villas, all in one process per villa. Usage: VILLA=G41 ... python lines_tune.py <street maps> <strict> <soft>    one JSON line per setting"""
import sys, os, json, itertools
import numpy as np, lines as L
P, A, H = L.P, L.A, L.H; D = H.plan(sys.argv[1], sys.argv[2], 0); PQ = dict(x=("front", "back"), y=("west", "east")); E = {ax: {s: e for s in pq if (e := L.evidence(sys.argv[3], s, 0, D)) is not None} for ax, pq in PQ.items()}
G = json.loads(os.environ.get("GRID", '{"th": [60, 150, 300], "LEAST": [0.8, 1.5, 2.5], "VETO": [0, 0.3, 1.0], "BIG": [0, 600, 1e9], "WEAK": [1.0, 0.5]}'))
for v in itertools.product(*G.values()):
    k = dict(zip(G, v)); [setattr(L, a, b) for a, b in k.items() if a != "th"]; R = {}
    for ax, (p, q) in PQ.items():
        w, dep = (A.W, A.DEPTH) if ax == "x" else (A.DEPTH, A.W); m = L.marks(L.side_lines(sys.argv[3], p, q, 0, D, k["th"], E[ax])); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m; R[ax] = H.score(P.merge([D[ax], m]), ax, 0)
    print(json.dumps(dict(villa=os.environ["VILLA"], set=k, R=R, floor=0, status="simulated")))
