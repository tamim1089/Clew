"""After the judgement. 1. HEARD METRES: true wall with a peak within 0.20 m that is at least 10 dB over the best-case shell (exact, hollow), per side and the four sides joined; same for walls moved 2.5 m in depth. 2. With those labels: does a heard wall beat a loud false piece in simple features (rows, places, bands)? G502, simulated.
Pieces = peaks in depth of a row's own level (or of the mean of both rows) with excess of at least 10 dB. true: within 0.20 m of a true wall. false: more than 0.40 m from every one. Rule: linear, learned on three sides, tried on the fourth.
Usage: VILLA=G502 python sim/lab/bare_house_heard.py"""
import bare_house_score as B; from bare_house_score import *; import up_subtract_test as U
def band(fn, side, row, k):                               # level2 with one band part: the pattern of the others set to zero
    f0 = B.match; B.match = lambda S, x, d, F, T, G: f0(S, x, d, F, T * (np.arange(F.shape[-1]) == k), G)
    try: return level2(fn, side, row, None)[2]
    finally: B.match = f0
def auc(s, y): r = np.argsort(np.argsort(s)) + 1.; n = y.sum(); return (r[y == 1].sum() - n * (n + 1) / 2) / (n * (len(y) - n)) if 0 < n < len(y) else np.nan
SH = (0., 2.5); J = {(m, sh): {} for m in ("either row", "mean of rows") for sh in SH}; X, y, y2, sd, nm = [], [], [], [], []
for s in SD:
    q = {}
    for r in ROWS:
        x, G, M = level2(f"{P}REAL_hollow_{v}_{s}.npz", s, r, None); S = level2(f"{P}SHELL_fair_hollow_{v}_{s}.npz", s, r, None)[2]; S = np.maximum(maximum_filter1d(np.nan_to_num(S, nan=-999.), 2 * int(.10 / DG) + 1, axis=1), FLOOR); q[r] = (M, M - S)
    mean = tuple(np.mean([q[r][k] for r in ROWS], 0) for k in (0, 1)); loud = lambda t: peaks(t[0]) & (np.nan_to_num(t[1], nan=-999.) >= 10); PK = {"either row": loud(q["main"]) | loud(q["high"]), "mean of rows": loud(mean)}; has, at = truth(s, x); ax = "x" if s in ("back", "front") else "y"; names = [w["name"] for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; o = []
    for (m, sh), D in J.items():
        h = 0
        for n in range(len(has)):
            for i in np.flatnonzero(has[n]): t = bool((np.abs(G[PK[m][i]] - at[n, i] - sh) <= .20).any()); h += t; k = (names[n], round(float(x[i]), 1)); D[k] = D.get(k, False) or t
        o.append(f"{m}{', walls moved' if sh else ''} {h / has.sum():.2f}")
    print(f"{v} {s:5s} {has.sum() * .1:.1f} m: heard " + " | ".join(o), flush=True)
    bd = {r: [band(f"{P}REAL_hollow_{v}_{s}.npz", s, r, k) for k in range(4)] for r in ROWS}; pk = PK["mean of rows"]; wide_ = maximum_filter1d(pk.astype(np.uint8), 11, axis=1)      # a piece at the same depth within 0.15 m
    for i, j in zip(*np.nonzero(pk)):
        d0, d2 = (np.where(has[:, i], np.abs(at[:, i] + c - G[j]), 9.).min() for c in SH); b = np.array([np.mean([bd[r][k][i, j] for r in ROWS]) for k in range(4)]); X.append([mean[0][i, j], q["main"][0][i, j] - q["high"][0][i, j], *(b - b.mean())[:3], wide_[max(0, i - 10):i + 11, j].mean(), G[j]]); y.append(1 if d0 <= .2 else 0 if d0 > .4 else -1); y2.append(1 if d2 <= .2 else 0 if d2 > .4 else -1); sd.append(s); nm.append(mean[1][i, j])
for (m, sh), D in J.items(): print(f"four sides joined, {m}{', walls moved 2.5 m' if sh else ''}: heard {np.mean(list(D.values())):.2f} of {len(D) * .1:.1f} m; " + (", ".join(f"{w} {np.mean([t for k, t in D.items() if k[0] == w]):.2f}" for w in sorted({k[0] for k in D})) if not sh else ""))
X, sd, nm = np.array(X), np.array(sd), np.array(nm); F_ = ["level", "main minus high row", "band 1", "band 2", "band 3", "length along the wall", "depth"]
for lab, y_ in (("true walls", np.array(y)), ("CONTROL walls moved 2.5 m", np.array(y2))):
    k = y_ >= 0; A, a, t = X[k], sd[k], y_[k]; Z = np.full(len(t), np.nan); per = {}
    for s in SD:
        tr, te = a != s, a == s
        if len(set(t[tr])) < 2 or not te.any(): continue
        mu, sg = A[tr].mean(0), A[tr].std(0) + 1e-9; Q = (A - mu) / sg; C = .5 * (np.cov(Q[tr & (t == 1)].T) + np.cov(Q[tr & (t == 0)].T)); C = .8 * C + .2 * np.trace(C) / len(C) * np.eye(len(C)); Z[te] = Q[te] @ np.linalg.solve(C, Q[tr & (t == 1)].mean(0) - Q[tr & (t == 0)].mean(0)); per[s] = (round(float(auc(Z[te], t[te])), 2), int(t[te].sum()), int((t[te] == 0).sum()))
    w = [(q[0], q[1] * q[2]) for q in per.values() if np.isfinite(q[0])]
    if not w: print(f"{lab}: {t.sum()} heard pieces, {(t == 0).sum()} loud false ones, no side has both, no number"); continue
    print(f"{lab}: {t.sum()} heard pieces, {(t == 0).sum()} loud false ones | true beats false, side left out: {sum(p * n for p, n in w) / sum(n for _, n in w):.2f} (pairs from the same side) | per side (number, true, false) {per}\n     one feature alone, all sides: " + ", ".join(f"{n} {auc(A[:, c], t):.2f}" for c, n in enumerate(F_)) + f", excess over the shell {auc(nm[k], t):.2f}")
