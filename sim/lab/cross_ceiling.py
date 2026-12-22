"""Best case for sending through the house: how much of the wall plan can come out when every straight line's loss is known? Calculated with straight rays, no wave simulation, so an upper limit for that idea with this solver. The true plan makes the data and gives the score, the solver does not see it.
Data: senders and receivers every STEP m on all four sides at the walking distance; every inner wall costs 8 dB / cos(angle) (at most 30 dB), an open doorway nothing. BLUR = mean over lines shifted by up to 0.3 m (Fresnel zone at 3 GHz and 15 m, radius about 0.6 m). NOISE dB per line. FURN = 1: things taller than 1.2 m cost 25 (metal) or 3 dB.
Solver: loss = sum of wall pieces 0.5 m long on lines every 0.1 m in both directions, none negative, few pieces preferred (projected gradient with an L1 price); pieces over CUT dB are drawn. The limit CUT is one fixed number, not tuned per case.
PREDICTION, written 2026-12-22 12:55 before the first run, shown share / wrong share of drawn metres: exact 0.90 / 0.05; blur and 3.5 dB noise 0.70 / 0.15; with furniture 0.55 / 0.30. Under 0.60 shown in the exact case = the idea cannot carry the walls alone.
RESULT 12:54, price 0.02, G502 / G501: exact 0.80 / 0.81 shown, 0.01 wrong; blur and noise 0.37 / 0.48, 0.00 / 0.02 wrong; with furniture 0.34 / 0.48, 0.12 / 0.08 wrong; house without inner walls: nothing drawn. The prediction missed: fewer walls and far fewer false ones.
Limits: noise is independent from line to line and all walls cost the same, a real house does neither.
COR=1, written 13:15 before its first run: the error measured by the walls agent in the full field of G502 (cross6.py: 4.3 to 6.5 dB, alike for neighbours) in place of independent 3.5 dB. PREDICTION: with furniture 0.20 shown, 0.35 wrong; the house without inner walls gets false walls. LIMIT: under 0.30 shown or over 0.20 wrong with furniture, in G501 or G502 = method 6 is stopped as carrier of the walls.
RESULT 13:16, COR=1, with furniture: G502 0.31 / 0.21 and 0.28 / 0.35 (two error seeds), G501 0.43 / 0.07; without inner walls 0 and 0.5 m drawn. LIMIT BROKEN on G502: method 6 stopped as carrier of the walls. cross_judge.py asks whether it can still reject false walls.
Usage: VILLA=G502 HARD=1 PYTHONPATH=sim:sim/lab python sim/lab/cross_ceiling.py"""
import os, time, numpy as np, scipy.sparse as sp, lines as L
V, P = L.H.V, L.P; v = os.environ["VILLA"]; Dp = V.OUT["depth"]; W = 15.; STEP = .3; LOSS = 8.; CUT = float(os.environ.get("CUT", 3)); PRICE = float(os.environ.get("PRICE", .02)); rng = np.random.default_rng(7)
inn = [w for w in V.WALLS if w["name"].startswith("g_")]; G = V.DISTS
S = {"front": [(x, -G["front"]) for x in np.arange(-1, W + 1, STEP)], "back": [(x, Dp + G["back"]) for x in np.arange(-1, W + 1, STEP)], "west": [(-G["west"], y) for y in np.arange(-1, Dp + 1, STEP)], "east": [(W + G["east"], y) for y in np.arange(-1, Dp + 1, STEP)]}
R = np.concatenate([np.array([(*p, *q) for p in S[a] for q in S[b]]) for a, b in (("front", "back"), ("west", "east"), ("front", "west"), ("front", "east"), ("back", "west"), ("back", "east"))])
def cross(R, ax, at):
    """Where each line meets the endless wall line (nan = never) and 1 / cos(angle) to the wall's normal"""
    k = 1 if ax == "x" else 0; o = 1 - k; d = R[:, 2 + k] - R[:, k]; d = np.where(abs(d) < 1e-9, 1e-9, d); t = (at - R[:, k]) / d; u = R[:, o] + t * (R[:, 2 + o] - R[:, o]); return np.where((t > 0) & (t < 1), u, np.nan), np.hypot(R[:, 2] - R[:, 0], R[:, 3] - R[:, 1]) / abs(d)
def truth(R, furn):
    y = np.zeros(len(R))
    for w in inn:
        u, c = cross(R, w["axis"], w["at"]); on = (u > w["a"]) & (u < w["b"])
        for a, b in [q[:2] for q in w["doors"]]: on &= ~((u > a) & (u < b))
        y += np.where(on, np.minimum(LOSS * c, 30), 0)
    if furn:
        for n, b in [(o[0], o[1]) for o in P.O.scene_objects(0., 3.5)]:
            if n.startswith(("door", "win", "step")) or b[5] < 1.2 or b[4] > 1.6: continue
            q = np.zeros(len(R), bool)
            for ax, at, lo, hi in (("y", b[0], b[2], b[3]), ("y", b[1], b[2], b[3]), ("x", b[2], b[0], b[1]), ("x", b[3], b[0], b[1])): u, _ = cross(R, ax, at); q |= (u > lo) & (u < hi)
            y += q * (25. if any(k in n for k in ("fridge", "washer", "oven", "metal", "heater", "duct", "safe")) else 3.)
    return y
PC = [(ax, at, a) for ax, D, Wd in (("x", Dp, W), ("y", W, Dp)) for at in np.arange(.4, D - .35, .1) for a in np.arange(0, Wd, .5)]
def matrix(R):
    I, J, X = [], [], []; n = 0
    for ax, D, Wd in (("x", Dp, W), ("y", W, Dp)):
        m = len(np.arange(0, Wd, .5))
        for at in np.arange(.4, D - .35, .1): u, c = cross(R, ax, at); k = np.flatnonzero((u > 0) & (u < Wd)); I.append(k); J.append(n + np.minimum((u[k] / .5).astype(int), m - 1)); X.append(np.minimum(c[k], 30 / LOSS)); n += m
    return sp.csr_matrix((np.concatenate(X), (np.concatenate(I), np.concatenate(J))), (len(R), n))
def shifted(R, s): d = R[:, 2:] - R[:, :2]; q = np.c_[-d[:, 1], d[:, 0]] / np.hypot(*d.T)[:, None] * s; return R + np.c_[q, q]
def solve(A, y, price, n=600):
    x = z = np.zeros(A.shape[1]); t = 1.; b = np.ones(A.shape[1])
    for _ in range(25): b = A.T @ (A @ b); lip = np.linalg.norm(b); b /= lip
    for _ in range(n): new = np.maximum(z - (A.T @ (A @ z - y) + price) / lip, 0); t2 = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = new + (t - 1) / t2 * (new - x); x, t = new, t2
    return x
COR = os.environ.get("COR") == "1"; AMP = float(os.environ.get("NOISE", 5.5 if COR else 3.5)); rng = np.random.default_rng(int(os.environ.get("ERR_SEED", 7)))
def err(amp):
    """Error of the lines in dB. COR=1: alike for neighbours, as measured in the full field of G502 (0.66 at 0.25 m, 0.42 at 0.5 m, about 0.25 out to 2 m; taken the same for sender and receiver shifts)"""
    if not COR: return amp * rng.standard_normal(len(R))
    root = lambda n, c: np.linalg.cholesky(c(abs(np.subtract.outer(np.arange(n), np.arange(n))) * STEP) + 1e-6 * np.eye(n)); out = []
    for a, b in (("front", "back"), ("west", "east"), ("front", "west"), ("front", "east"), ("back", "west"), ("back", "east")):
        n, m = len(S[a]), len(S[b]); g = lambda c: root(n, c) @ rng.standard_normal((n, m)) @ root(m, c).T; out.append((.75 ** .5 * g(lambda d: np.exp(-d / .38)) + .5 * g(lambda d: np.exp(-(d / 4.) ** 2))).ravel())
    return amp * np.concatenate(out)
A = matrix(R); SH = (-.3, -.15, 0, .15, .3); AB = sum(matrix(shifted(R, s)) for s in SH) / len(SH); print(f"{v}: {len(R)} lines, {A.shape[1]} wall pieces, simulated by straight rays", flush=True)
for name, blur, noise, furn in () if __name__ != "__main__" else (("exact", 0, 0, 0), (f"blur, {AMP} dB noise", 1, AMP, 0), (f"blur, {AMP} dB, furniture", 1, AMP, 1), (f"no inner walls, blur, {AMP} dB", 1, AMP, -1)):
    t0 = time.time(); f = lambda q: truth(q, furn == 1) if furn >= 0 else np.zeros(len(q)); y = sum(f(shifted(R, s)) for s in SH) / len(SH) if blur else f(R); y = y + err(noise); M = AB if blur else A
    x = solve(M, y, PRICE * len(R) / 100 * max(noise, .5)); got = [(*PC[i], x[i]) for i in np.flatnonzero(x > CUT)]; out = []; ok = tr = dr = fa = 0.
    for ax in "xy":
        d = np.array([(s, at) for a_, at, a, _ in got if a_ == ax for s in np.arange(a + P.XB / 2, a + .5, P.XB)]).reshape(-1, 2); s_, t_ = P.score(d, ax)[:2]; ok += s_; tr += t_; T = P.truth(ax)
        bad = np.array([not any(abs(q - at) <= P.S.TOL_GHOST and any(a - .05 <= s <= b + .05 for a, b in spn) for _, at, spn in T) for s, q in d], bool); m = lambda e: len(np.unique(np.c_[np.floor(e[:, 0] / P.XB), np.floor(e[:, 1] / .3)], axis=0)) * P.XB if len(e) else 0.; dr += m(d); fa += m(d[bad]) if len(d) else 0
    print(f"  {name:30s} shown {ok:.1f} of {tr:.1f} m ({ok / tr:.2f}), drawn {dr:.1f} m, wrong {fa:.1f} m ({fa / max(dr, .01):.2f}), rest {np.std(M @ x - y):.1f} dB, {time.time() - t0:.0f} s", flush=True)
