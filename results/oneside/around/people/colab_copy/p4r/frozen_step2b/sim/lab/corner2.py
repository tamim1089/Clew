# Look count for corners. Rule fixed before any result was seen:
#   a corner is a 2D local maximum (0.5 m window) of the stretch-summed image S1, at least 13 dB over the
#   median of S1 inside the house, with effective look count N = S1^2 / S2 >= 2 (S2 = sum of squared stretch
#   images), lying within 0.2 m in y and 0.3 m in x of a facing wall the detector kept.
# Physics: a dihedral returns energy over its 90 deg opening, so several 2.5 m stretches see it about equally;
# the specular point of a flat wall is seen from about one stretch (N near 1).
import sys, time; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, oneside as O, json
from scipy.ndimage import maximum_filter
case = "A_bnd"
H, tx, rx, f = O.load(case)
O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
rng = np.random.default_rng(9)
xs = np.arange(-0.5, 15.5 + 1e-9, 0.05); ys = np.arange(0.3, 12.5 + 1e-9, 0.05)
X, Y = np.meshgrid(xs, ys, indexing="ij"); S1 = np.zeros(X.size); S2 = np.zeros(X.size); t0 = time.time()
for zlo in O.passes_of(tx):
    m = O.pass_mask(tx, rx, zlo)
    Hn = O.add_noise(H[m], f, O.t_eq(tx, m), rng)[0]
    P, dL = O.profiles(Hn, f); t, r = tx[m], rx[m]; sid = O.stretch_ids(t, r)
    pts = np.stack([X.ravel(), Y.ravel(), np.full(X.size, zlo + 0.2)], 1)
    for sv in np.unique(sid):
        k = sid == sv
        I = np.abs(O.bp_points(P[k], dL, f[0], t[k], r[k], pts, O.walls_known(case))) ** 2
        S1 += I; S2 += I ** 2
print(f"image {time.time()-t0:.0f} s", flush=True)
S1 = S1.reshape(X.shape); S2 = S2.reshape(X.shape); N = S1 ** 2 / np.maximum(S2, 1e-300)
np.savez("/home/hex/Clew/data/oneside/corner2_A_bnd.npz", S1=S1, S2=S2, xs=xs, ys=ys)
d = np.load("/home/hex/Clew/data/oneside/linetest_A_bnd.npz")
walls = O.clean_walls(O.detect(d["M"], d["ys"]), d["xc"], rev_gap=2.0)[0]
med = np.median(S1[:, (ys > 0.3) & (ys < 12.0)])
pk = (S1 == maximum_filter(S1, size=11)) & (S1 > 20 * med) & (N >= 2.0)
cands = []
for i, j in zip(*np.where(pk)):
    x0, y0 = xs[i], ys[j]
    if y0 < 0.5: continue
    on = [w for w in walls if abs(w[0] - y0) <= 0.2 and w[1] - 0.3 <= x0 <= w[2] + 0.3]
    if on: cands.append((round(float(x0), 2), round(float(on[0][0]), 2), round(float(10 * np.log10(S1[i, j] / med)), 1), round(float(N[i, j]), 2)))
cands.sort()
fy = sorted({w[0] for w in walls})
implied = []
for x0, yw, lvl, n in cands:
    front = [w[0] for w in walls if w[0] < yw - 0.3 and w[1] - 0.3 <= x0 <= w[2] + 0.3]
    implied.append((x0, max(front) if front else 0.0, yw))
truth = O.perp_truth(); tot = sum(s1 - s0 for _, s0, s1 in truth); cov = gl = 0.0
for x0, ya, yb in implied:
    ov = sum(max(0.0, min(yb, s1) - max(ya, s0)) for a, s0, s1 in truth if abs(a - x0) <= 0.15)
    cov += ov; gl += (yb - ya) - ov
L = sum(yb - ya for _, ya, yb in implied)
# look count at the true corners, for the record (computed after the rule was applied)
tc = [(6.0, 5.0), (10.0, 5.0), (0.0, 5.0), (15.0, 5.0), (0.0, 12.0), (15.0, 12.0), (10.0, 12.0)]
at_true = []
for xc_, yc_ in tc:
    i = np.argmin(abs(xs - xc_)); j = np.argmin(abs(ys - yc_)); sl = (slice(max(0, i-6), i+7), slice(max(0, j-6), j+7))
    k = np.unravel_index(np.argmax(S1[sl]), S1[sl].shape)
    at_true.append((xc_, yc_, round(float(10*np.log10(S1[sl][k]/med)), 1), round(float(N[sl][k]), 2)))
out = dict(status="simulated", rule="local max 0.5 m, >= 13 dB over house median, look count >= 2, on a kept facing wall",
           corners=cands, implied=implied, perp_found_or_implied=round(cov / tot, 3), ghost=round(gl / max(L, 1e-9), 3),
           true_corners_level_db_and_looks=at_true)
print(json.dumps(out))
json.dump(out, open("/home/hex/Clew/results/oneside/m2_lookcount.json", "w"), indent=1)
