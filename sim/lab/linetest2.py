import sys; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from scipy.ndimage import uniform_filter1d
from linetest import line_detect
def norm(M, ys):
    fl = np.median(M[:, (ys > 6.0) & (ys < 12.4)], axis=1, keepdims=True)
    return np.where(fl > 0, M / np.where(fl > 0, fl, 1), 0.0)
for case in (("A_bnd", "A_nob") if __name__ == "__main__" else ()):
    d = np.load(f"/home/hex/Clew/data/oneside/linetest_{case}.npz"); M, M0, ys, xc = d["M"], d["M0"], d["ys"], d["xc"]
    gap = 2.0 if "bnd" in case else None
    for L in (0.25, 0.5, 1.0, 2.0):
        n = max(1, int(round(L / O.XBIN)))
        S = uniform_filter1d(norm(M, ys), n, axis=0); S0 = uniform_filter1d(norm(M0, ys), n, axis=0)
        thr = S0[:, ys > -0.3].max()
        w = O.clean_walls(line_detect(S, ys, thr), xc, rev_gap=gap)[0]
        sc = O.score_segments(w, xc)
        print(case, f"L={L} thr={10*np.log10(thr):.1f} dB", {k: sc[k] for k in ("found_facing", "found", "ghost", "wall_err_m", "per_wall_found")}, flush=True)
