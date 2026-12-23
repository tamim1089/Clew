"""Row P1.2.7: are inner wall pieces under 1.0 m drawn less often than longer ones? Stored street scans, frozen rule (crane_far_v4), simulated.
Same counting as fox_batch.py, only the cut is 1.0 m as the row asks. Also counts inner doorways with and without a leaf (P1.2.8).
Run one house per call: python3 sim/lab/heron_short_walls.py <file.npz>"""
import sys, io, contextlib, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
with contextlib.redirect_stdout(io.StringIO()):
    q, M = F.V.face(sys.argv[1])
got = {}
for k, z in M:
    got.setdefault(k, []).append(z)
u = q["u"]; short = [0, 0]; long = [0, 0]; doors = []
for w in (w for w in q["W"] if w["z"][0] < 3):
    edges = [w["a"]] + [e for d in sorted(w["doors"]) for e in d] + [w["b"]]
    doors += [tuple(d) for d in w["doors"]]
    for a, b in zip(edges[::2], edges[1::2]):
        for k in np.flatnonzero((u > a) & (u < b)) if b - a >= .15 else []:
            c = short if b - a < 1.0 else long
            c[0] += any(abs(w["at"] - p) <= .2 for p in got.get(k, [])); c[1] += 1
print(q["h"], "short", short[0], short[1], "long", long[0], long[1], "doorways", len(doors))
