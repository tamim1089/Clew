"""Drop dots at depths that can be worked out from outside the house: street fronts (distance behind the officer) and upstairs window,
slab and parapet edges (heights from a photo). The wall score is also given with the true inner walls moved (score by luck), and a
control filter uses the same number of lines at random depths, so a filter that only deletes dots cannot look good.
Usage: VILLA=G7 HARD=1 WALK_Y=-3 python outside_filter.py <dots.bin> <zlo> <zhi> [tol]"""
import sys, json, os
import numpy as np, villas20_score as S, ghost_who as G
V, O, XC = S.V, S.O, S.XC


def lines(z, yp):
    beh, zs = G.outside(); return np.array(G.edge_lines(z, yp, zs) + G.street_lines(z, yp, beh))


def stats(d, zt):
    ix = np.clip(((d[:, 0] + 1.0) / O.XBIN).astype(int), 0, len(XC) - 1); W = S.facing(zt); ins = set(S.INSIDE.tolist()); at = {}; objs = O.scene_objects(0.0, 3.5)
    for a, y in zip(ix, d[:, 1]): at.setdefault(int(a), []).append(float(y))
    inner = [(y, b) for _, y, b in W if y > 0.3]; cov = lambda sh: float(np.mean([min((abs(q - (y + sh)) for q in at.get(a, [])), default=9) <= S.TOL for y, b in inner for a in sorted(b)]))
    n = g = 0
    for a, y, z in zip(ix, d[:, 1], d[:, 2]):
        if y <= 0.3 or int(a) not in ins: continue
        n += 1
        g += not (any(int(a) in b and abs(y - yw) <= S.TOL_GHOST for _, yw, b in W) or any(b[0] - 0.3 <= XC[a] <= b[1] + 0.3 and b[2] - 0.25 <= y <= b[3] + 0.25 and b[4] <= z + 0.3 and b[5] >= z - 0.3 for _, b in objs))
    return [round(cov(0), 3), round(float(np.mean([cov(s) for s in np.r_[np.arange(-1.5, -0.34, 0.1), np.arange(0.35, 1.51, 0.1)]])), 3), round(g / max(n, 1), 3), n]


if __name__ == "__main__":
    D = np.fromfile(sys.argv[1], np.float32).reshape(-1, 5); lo, hi = float(sys.argv[2]), float(sys.argv[3]); tol = float(sys.argv[4]) if len(sys.argv) > 4 else 0.12; yp = float(V.WALK_Y)
    d = D[(D[:, 2] >= lo - 0.05) & (D[:, 2] <= hi + 0.05)]; zt = round((lo + hi) / 2, 2); zz = np.round(d[:, 2], 2); L = {z: lines(float(z), yp) for z in np.unique(zz)}; rng = np.random.default_rng(0)
    cut = lambda LL: d[[not (y > 0.3 and np.any(np.abs(LL[z] - y) <= tol)) for y, z in zip(d[:, 1], zz)]]
    n_in = int(np.mean([np.sum((q > 0.3) & (q < 12.5)) for q in L.values()])); R = [stats(cut({z: r for z in L}), zt) for r in (rng.uniform(0.3, 12.5, n_in) for _ in range(10))]
    print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], tol=tol, lines=n_in, before=stats(d, zt), filtered=stats(cut(L), zt), random_filter=np.mean(R, 0).round(3).tolist())))
