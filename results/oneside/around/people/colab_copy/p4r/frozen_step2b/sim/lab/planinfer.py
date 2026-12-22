# Whole-wall decisions (no plan library). Rules fixed before any truth score:
#  evidence e(x,y) = min over the two passes of 10log10(noise-normalised map, max within +-6 cm of y)
#     (a wall is full height, so both the 1.1-1.5 m and the 1.8-2.2 m pass must see it; low furniture fails)
#  per candidate depth y, a two-state Viterbi along x: wall bins earn e - tau, a state switch costs LAM
#  segments shorter than 0.8 m dropped; in y, the strongest segment wins within 0.3 m; repeat filter as M1
#  tau is the smallest value for which two noise-only maps of the same walk give at most 0.5 m of wall in total
import sys, json; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from scipy.ndimage import maximum_filter1d
from rows import per_wall, ghost
LAM, MINLEN, YSEP = 20.0, 0.8, 0.3

def nmap(M, ys):
    fl = np.median(M[:, (ys > 6.0) & (ys < 12.4)], axis=1, keepdims=True)
    Mn = np.where(fl > 0, M / np.where(fl > 0, fl, 1), 1e-3)
    return 10 * np.log10(maximum_filter1d(np.maximum(Mn, 1e-3), 7, axis=1))

def viterbi(E, tau, lam=LAM):
    """E: (nx, ny) evidence in dB. Returns boolean (nx, ny) wall mask, best path per y column."""
    nx, ny = E.shape; s1 = E - tau
    V0 = np.zeros(ny); V1 = s1[0].copy(); b0 = np.zeros((nx, ny), bool); b1 = np.zeros((nx, ny), bool)
    for i in range(1, nx):
        f00, f10 = V0, V1 - lam; f01, f11 = V0 - lam, V1
        b0[i] = f10 > f00; b1[i] = f11 >= f01
        V0, V1 = np.maximum(f00, f10), np.maximum(f01, f11) + s1[i]
    st = V1 > V0; mask = np.zeros((nx, ny), bool)
    for i in range(nx - 1, -1, -1):
        mask[i] = st
        st = np.where(st, b1[i], b0[i])
    return mask

def segments(mask, E, ys, xc):
    segs = []
    for j in np.where((ys > -0.3) & (ys < 12.45))[0]:
        col = mask[:, j]
        if not col.any(): continue
        d = np.diff(np.r_[0, col.astype(int), 0]); st = np.where(d == 1)[0]; en = np.where(d == -1)[0]
        for a, b in zip(st, en):
            if (b - a) * O.XBIN >= MINLEN - 1e-9:
                segs.append((float(ys[j]), float(xc[a]), float(xc[b - 1]), float(E[a:b, j].mean()), int(b - a), float((E[a:b, j]).sum())))
    segs.sort(key=lambda s: -s[5]); keep = []
    for s in segs:
        if any(abs(k[0] - s[0]) < YSEP and min(k[2], s[2]) - max(k[1], s[1]) > 0.5 * (s[2] - s[1]) for k in keep): continue
        keep.append(s)
    return [s[:5] for s in keep]

def maps(case, seed, zero=False):
    H, tx, rx, f = O.load(case)
    if zero:
        orig = O.load; O.load = lambda c: (np.zeros_like(H), tx, rx, f)
    out = []
    for zlo in O.passes_of(tx):
        M, ys, xc = O.wall_map(case, seed=seed, passes=(zlo,)); out.append(nmap(M, ys))
    if zero: O.load = orig
    return out, ys, xc

if __name__ == "__main__":
    res = {}
    for case, gap in (("A_bnd", 2.0), ("A_bnd_dir", 2.0), ("A_nob", None), ("A_nob_dir", None)):
        H, tx, rx, f = O.load(case); O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
        noise = [np.minimum(*maps(case, s, zero=True)[0]) for s in (11, 12)]
        (ec, er), ys, xc = maps(case, 1); E = np.minimum(ec, er)
        tau = None
        for t in np.arange(2.0, 20.01, 0.5):
            tot = sum(sum(s[2] - s[1] + O.XBIN for s in segments(viterbi(N, t), N, ys, xc)) for N in noise)
            if tot <= 0.5: tau = float(t); break
        segs = segments(viterbi(E, tau), E, ys, xc)
        walls, objs, reps = O.clean_walls([(i, y, l) for y, a, b, l, n in segs for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]], xc, min_len=MINLEN, rev_gap=gap)
        # baseline on the same noise draw for a fair row
        Mb, _, _ = O.wall_map(case, seed=1)
        wb = O.clean_walls(O.detect(Mb, ys), xc, rev_gap=gap)[0]
        res[case] = dict(tau_db=tau, plan=dict(per_wall=per_wall(walls, xc, 1.5), false=ghost(walls, xc, 1.5)),
                         baseline=dict(per_wall=per_wall(wb, xc, 1.5), false=ghost(wb, xc, 1.5)))
        print(case, json.dumps(res[case], default=str), flush=True)
    json.dump(res, open("/home/hex/Clew/results/oneside/plan_infer.json", "w"), indent=1, default=str)
