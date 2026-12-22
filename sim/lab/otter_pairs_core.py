"""pairs() and score() of otter_pairs.py, taking the marks as an argument. CASES as declared."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C
u, v, WL = C.u, C.v, C.WL
CASES = [("west first (as set)", .10, .30, 0.), ("east first", -.30, -.10, 0.), ("thick 0.5-0.7, west first", .50, .70, 0.), ("thick 0.5-0.7, east first", -.70, -.50, 0.),
         ("west first, walls +1.0", .10, .30, 1.0), ("west first, walls -1.0", .10, .30, -1.0), ("east first, walls +1.0", -.30, -.10, 1.0), ("east first, walls -1.0", -.30, -.10, -1.0)]

def pairs(on, lo, hi):
    out = np.zeros((len(u), len(v)), bool)
    for k in range(len(u)):
        w, e = np.flatnonzero(on["west"][k]), np.flatnonzero(on["east"][k])
        if len(w) and len(e):
            d = v[e][None] - v[w][:, None]; a, b = np.nonzero((d >= lo - 1e-6) & (d <= hi + 1e-6)); out[k, (w[a] + e[b]) // 2] = True
    return out

def score(on, shift=0.):
    W2 = [dict(w, at=w["at"] + shift) for w in WL]; W, at, has, hd = C.truth(W2)
    _, dr, wr, _ = C.count(on, W2); _, _, wf, _ = C.count(on, W2, True)
    hit = {W[n]["name"]: sum((np.abs(v[on[k]] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])) * .1 for n in range(len(W))}
    return sum(hit.values()) / (has.sum() * .1), wr / max(dr, 1e-9), dr, wf / max(dr, 1e-9), hit
