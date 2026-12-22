import sys; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from scipy.ndimage import uniform_filter1d
from linetest import line_detect
from linetest2 import norm
for case in ("A_bnd", "A_nob"):
    d = np.load(f"/home/hex/Clew/data/oneside/linetest_{case}.npz"); M, M0, ys, xc = d["M"], d["M0"], d["ys"], d["xc"]
    gap = 2.0 if "bnd" in case else None
    sets = {"baseline": O.detect(M, ys)}
    for L in (0.25, 1.0):
        n = max(1, int(round(L / O.XBIN)))
        S = uniform_filter1d(norm(M, ys), n, axis=0); S0 = uniform_filter1d(norm(M0, ys), n, axis=0)
        sets[f"line {L} m"] = line_detect(S, ys, S0[:, ys > -0.3].max())
    for k, dets in sets.items():
        w, o, r = O.clean_walls(dets, xc, rev_gap=gap)
        sc = O.score_scene(w + o, xc)
        print(case, f"{k:11s}", {kk: sc[kk] for kk in ("found_facing", "ghost", "object_bins")}, "objects:", ", ".join(sc["objects_seen"]))
