"""Method 6 as a judge of proposed wall pieces, on full-field levels (cross6.py runs). Same proposals and same least squares as cross_judge.py (lead); data = level of the first arrival, distance and outer walls taken off. Plan used for proposals and score. Simulated.
Lines through columns, windows, outside doors: OUTSIDE=out (left out, main) or OUTSIDE=const (one constant for each of the three kinds).
Usage: VILLA=G501 HARD=1 PYTHONPATH=sim:sim/lab python cross_judge_field.py <folder> <shut|none|made> [T]      made = straight-line data with the measured error, to test the code"""
import os, sys, numpy as np; from scipy.optimize import nnls
import cross_ceiling as X, cross6 as Q
folder, kind = sys.argv[1:3]; HOW = os.environ.get("OUTSIDE", "out"); DRAWS = int(os.environ.get("DRAWS", 20)); V = Q.V; ORD = ("front", "back", "west", "east")
def slab(c): er = Q.OUT[0] - 1j * Q.OUT[1] / (2 * np.pi * Q.F * 8.8541878128e-12); s = np.sqrt(er - 1 + c * c); r = (c - s) / (c + s); k = 2 * np.pi * Q.F / Q.C; ph = np.exp(-1j * k * s * .2); return (1 - r * r) * ph / (1 - r * r * ph ** 2) * np.exp(1j * k * c * .2)
def outside(p, q):
    """how many columns, windows, outside doors the straight line meets; None if it misses the house or passes a corner"""
    n = [0, 0, 0]; hits = 0; cs = []
    for w in V.WALLS:
        if w["grp"] != "out" or not w["z"][0] <= Q.Z < w["z"][1]: continue
        i = 1 if w["axis"] == "x" else 0
        if (p[i] - w["at"]) * (q[i] - w["at"]) >= 0: continue
        u = p[1 - i] + (q[1 - i] - p[1 - i]) * (w["at"] - p[i]) / (q[i] - p[i])
        if not w["a"] < u < w["b"]: continue
        hits += 1; cs.append(abs(q[i] - p[i]) / np.hypot(*(q - p))); on = lambda L: any(d[0] <= u <= d[1] for d in L); n[0] += on(w["rc_s"]); n[1] += on([d for d in w["windows"] if d[2] < Q.Z < d[3]]); n[2] += on(w["doors"])
    return (n, cs) if hits == 2 else None
R, y, out, pair = [], [], [], []
for k, (s, u) in enumerate(Q.SEND):
    p = np.array(Q.place(s, u)); f = kind if kind != "made" else "shut"
    if kind != "made": D, air = np.load(f"{folder}/{f}_{k}.npz")["X"], (Q.air_of(folder, k) if os.path.exists(f"{folder}/airshared.npz") else np.load(f"{folder}/air_{k}.npz")["X"])
    for j, (rs, v) in enumerate(Q.RECV):
        if rs == s: continue
        r = np.array(Q.place(rs, v)); o = outside(p, r)
        if o is None: continue
        R.append((*p, *r)); out.append(o[0]); pair.append(tuple(sorted((s, rs), key=ORD.index))); lev = 0.
        if kind != "made": g = D[j] / air[j] / slab(o[1][0]) / slab(o[1][1]); d = np.arange(-.15, .85, .005); w = np.hanning(len(Q.F) + 2)[1:-1]; lev = -20 * np.log10((np.abs((g * w) @ np.exp(2j * np.pi * np.outer(Q.F, d) / Q.C)) / w.sum()).max())
        y.append(lev)
R, y, out = np.array(R), np.array(y), np.array(out, float); names = sorted(set(pair)); OFF = np.array([[q == n for n in names] for q in pair], float); RS = [X.shifted(R, s) for s in X.SH]
if kind == "made":
    r = np.random.default_rng(3); same = np.array([np.where((R[:, :2] == a[:2]).all(1), np.exp(-np.hypot(*(R[:, 2:] - a[2:]).T) / .5), 0) for a in R]); y = sum(X.truth(q, False) for q in RS) / len(RS) + 5.5 * np.linalg.cholesky(same + 1e-6 * np.eye(len(R))) @ r.normal(size=len(R)) + out @ [9, 9, 9]
use = (out.sum(1) == 0) if HOW == "out" else np.ones(len(R), bool); C = OFF if HOW == "out" else np.c_[OFF, out]; C = np.c_[C, -C][use]
def col(ax, at, a, b): return (sum((lambda u, c: np.where((u > a) & (u < b), np.minimum(c, 30 / X.LOSS), 0))(*X.cross(q, ax, at)) for q in RS) / len(RS))[use]
def solid(w): e = [w["a"]] + [v for q in sorted(w["doors"]) for v in q[:2]] + [w["b"]]; return [(e[i], e[i + 1]) for i in range(0, len(e), 2) if e[i + 1] - e[i] > .8]
TRUE = [(w["axis"], w["at"], p, min(p + 2, b)) for w in X.inn for a, b in solid(w) for p in np.arange(a, b - .8, 2.)]
def draw(rng):
    P = [(ax, at + .07 * rng.standard_normal(), a, b, i) for i, (ax, at, a, b) in enumerate(TRUE) if rng.random() < .6]; n = 2 * len(P)
    while n:
        ax = "xy"[rng.integers(2)]; D, L = (X.Dp, X.W) if ax == "x" else (X.W, X.Dp); at, a = rng.uniform(.5, D - .5), rng.uniform(0, L - 2)
        if any(w["axis"] == ax and abs(w["at"] - at) < .4 and w["a"] < a + 2 and w["b"] > a for w in X.inn): continue
        P.append((ax, at, a, a + 2, -1)); n -= 1
    B = np.stack([col(*q[:4]) for q in P], 1); M = np.c_[B, C]; x = nnls(M.T @ M + 1e-3 * np.eye(M.shape[1]), M.T @ y[use], maxiter=5000)[0][:len(P)]; return x, np.array([q[4] for q in P]), (B > 0).sum(0)
G = [draw(np.random.default_rng(100 + k)) for k in range(DRAWS)]; x, i, n = (np.concatenate([g[k] for g in G]) for k in range(3)); t = i >= 0; T = float(sys.argv[3]) if len(sys.argv) > 3 else float(np.percentile(x[~t], 95)); keep = x > T; rng = np.random.default_rng(5); ids = np.unique(i[t]); each = {k: keep[i == k] for k in ids}; bs = [np.concatenate([each[k] for k in rng.choice(ids, len(ids))]).mean() for _ in range(1000)]
print(f"{X.v} {kind}, outside lines {'left out' if HOW == 'out' else 'own constants'}: {use.sum()} of {len(R)} lines, {DRAWS} draws, {t.sum()} true proposals from {len(ids)} different pieces (of {len(TRUE)}), {(~t).sum()} false | T {T:.2f} dB{'' if len(sys.argv) > 3 else ' (set here)'} | true kept {keep[t].mean():.2f} (0.05 to 0.95 over the different pieces: {np.percentile(bs, 5):.2f} to {np.percentile(bs, 95):.2f}), false kept {keep[~t].mean():.2f}, all kept {keep.mean():.2f} | loss, middle: true {np.median(x[t]):.1f}, false {np.median(x[~t]):.1f} dB; a true beats a false {np.mean((x[t][:, None] > x[~t][None]) + .5 * (x[t][:, None] == x[~t][None])):.2f} | pieces no used line crosses: true {np.mean(n[t] == 0):.2f}, false {np.mean(n[~t] == 0):.2f}")
