"""Does the outside filter still work when the officer's tape and photo are off? Street distances and edge heights get a random error (normal, sd in metres),
the same error for both antenna rows, 5 draws per size. Filter and width are the frozen ones in outside_filter.py.
Usage: VILLA=G21 HARD=1 WALK_Y=-3 python filter_error.py <dots.bin> <zlo> <zhi>"""
import sys, json, os
import numpy as np, outside_filter as F, ghost_who as G

D = np.fromfile(sys.argv[1], np.float32).reshape(-1, 5); lo, hi = float(sys.argv[2]), float(sys.argv[3]); yp = float(F.V.WALK_Y); tol = 0.12
d = D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= hi + 0.05)]; zt = round((lo + hi) / 2, 2); zz = np.round(d[:, 2], 2); beh, zs = map(np.array, G.outside()); rng = np.random.default_rng(1)


def filtered(sd):
    b, h = beh + rng.normal(0, sd, len(beh)), zs + rng.normal(0, sd, len(zs)); L = {z: np.array(G.edge_lines(float(z), yp, h) + G.street_lines(float(z), yp, b)) for z in np.unique(zz)}
    return F.stats(d[[not (y > 0.3 and np.any(np.abs(L[z] - y) <= tol)) for y, z in zip(d[:, 1], zz)]], zt)


out = {str(sd): np.mean([filtered(sd) for _ in range(5 if sd else 1)], 0).round(3).tolist() for sd in (0, 0.05, 0.10, 0.20)}
print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], walk_y=yp, before=F.stats(d, zt), sd=out)))
