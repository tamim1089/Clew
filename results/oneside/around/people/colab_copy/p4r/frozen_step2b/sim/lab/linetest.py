# Line detector test: integrate the noise-normalised map along x (walls are long, Manhattan), threshold from a
# noise-only map of the same geometry (no truth used), then the same repeat removal and scorer as M1.
import sys, time; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, oneside as O
from scipy.ndimage import uniform_filter1d

def norm(M, ys):
    deep = (ys > 6.0) & (ys < 12.4)
    return M / np.median(M[:, deep], axis=1, keepdims=True)

def line_detect(S, ys, thr, cfar_db=6.0, guard=0.15, ref=0.6):
    dy = ys[1] - ys[0]; g = int(guard / dy); r = int(ref / dy); d = []
    for i in range(S.shape[0]):
        c = S[i]; pk = np.where((c[1:-1] >= c[:-2]) & (c[1:-1] >= c[2:]))[0] + 1
        for j in pk:
            if ys[j] < -0.3 or c[j] < thr: continue
            rc = np.r_[c[max(0, j-g-r):max(0, j-g)], c[j+g+1:j+g+1+r]]
            if len(rc) and 10*np.log10(c[j]/np.median(rc)) > cfar_db:
                d.append((i, ys[j], 10*np.log10(c[j])))
    return d

for case in (sys.argv[1:] if __name__ == "__main__" else []):
    H, tx, rx, f = O.load(case)
    O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    t0 = time.time(); M, ys, xc = O.wall_map(case); tm = time.time() - t0
    orig = O.load; O.load = lambda c: (np.zeros_like(H), tx, rx, f)
    M0, _, _ = O.wall_map(case, seed=7); O.load = orig
    np.savez(f"/home/hex/Clew/data/oneside/linetest_{case}.npz", M=M, M0=M0, ys=ys, xc=xc)
    gap = 2.0 if "bnd" in case else None
    base = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)[0]
    print(case, f"map {tm:.1f} s", "baseline", O.score_segments(base, xc), flush=True)
    for L in (0.5, 1.0, 2.0):
        n = max(1, int(round(L / O.XBIN)))
        S = uniform_filter1d(norm(M, ys), n, axis=0); S0 = uniform_filter1d(norm(M0, ys), n, axis=0)
        thr = S0[:, ys > -0.3].max()
        w = O.clean_walls(line_detect(S, ys, thr), xc, rev_gap=gap)[0]
        sc = O.score_segments(w, xc)
        print(case, f"L={L} thr={10*np.log10(thr):.1f} dB", {k: sc[k] for k in ("found_facing", "found", "ghost", "wall_err_m", "per_wall_found")}, flush=True)
