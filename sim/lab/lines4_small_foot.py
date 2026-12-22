"""Small wall rule with a foot row. FROZEN BEFORE ANY RUN on real scans (2026-12-22); definition below is complete, one version. Simulated scans. For learning on G502 to G505, honest test from G506 on.

Rows: main 2.0/2.3 m, foot 0.35/0.65 m (looks under the window sills). The 2.9/3.2 m row is not used (lead, G502: adds nothing). As scanned, nothing taken out.
For EACH row by itself a small model on seven inputs, each may push in one direction only:
  1 strength (up)      echo under the outer wall at the same place, plus the loss by distance 20 log((a + depth) / a), a = standing distance
  2 shape (up)         how far it stands over the 0.55 m of depth round it
  3 phase (up)         agreement over the height pairs of the row
  4 loudest nearer (down)
  5 far side (up)      input 1 seen from the opposite side
  6 continuity (up)    middle of input 1 over 4.5 m along the wall
  7 own wall (up)      outer wall's own echo here over its middle along the side, dB, measured by the radar. In front of a coated window it is about 7 to 11 dB louder; inputs 1, 5 and 6 are taken relative to it, so a wall behind a window looks weaker than it is.
CANNOT TELL, foot row only: within 0.3 m of an outdoor AC unit on that side, or within 1.2 m of a house corner (both visible from outside). Such a place of the nearer side is neither learned nor asked in this row; on the farther side only input 5 is missing.
Model of a row: 60 trees, 4 leaves, rate 0.1, at least 80 places a leaf, l2 10, half of the empty places, weight 2 for empty ones (as the small rule of 14:32).
Rows together: every row gives its evidence = log odds minus the log odds of its own learning set; the sum over the rows that can tell is added to the log odds of the main row's set. No row can tell: chance 0.
Then the frozen plan solver and the limit chosen on the other villas, as before.
Depth is no input; it enters only the distance loss.   Usage: python lines4_small_foot.py selftest      (made-up numbers only)
score: python lines4_small_foot.py score <profile> <out json> G502 G503 G504 G505     needs FOOT_OK=1, only after the lead's word"""
import os, sys, json, subprocess; os.environ.pop("WITH_BAND", None); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np; from scipy.ndimage import median_filter
import lines4_echo as E
USE = ("low", "foot"); UNIT, END, NEARWALL = .3, 1.2, .2; UP = [1, 1, 1, -1, 1, 1, 1]
def units(v):
    """Outdoor AC units per side: (from, to) along the side. Visible from outside."""
    c = "import json,villa as V\nU={s:[] for s in ('west','east','back','front')}\nfor u in V.FURNITURE:\n if u['cls']=='unit':\n  b=u['box']; s='front' if b[2]<0 else 'back' if b[3]>V.OUT['depth'] else 'west' if b[0]<0 else 'east'; U[s].append([float(q) for q in ((b[0],b[1]) if s in ('front','back') else (b[2],b[3]))])\nprint('@'+json.dumps(U))"
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", c], env=dict(os.environ, VILLA=v, HARD="1", PYTHONPATH="sim:sim/lab"), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]; return json.loads(r.stdout.split("@")[-1])
def own_wall(prof, v, side, row, nx):
    """Input 7 for the pieces of 0.5 m along one side"""
    lo, hi = E.ROWS[row]
    for k in E.SCANS[side]:
        f = f"{prof}/{v}_{k}.npz"
        if not os.path.exists(f): continue
        q = np.load(f); m = (q["z"][:, 0] >= lo - .01) & (q["z"][:, 1] <= hi + .01)
        if m.any(): A = E.dB(np.sqrt((np.abs(q["S"][m][:, :, np.abs(q["d"]) < NEARWALL]) ** 2).mean((0, 3))).max(1)); A = A - np.median(A); x = q["x"]; return np.array([A[np.abs(x - (i + .5) * E.PC) <= .26].mean() if (np.abs(x - (i + .5) * E.PC) <= .26).any() else np.nan for i in range(nx)])
    raise FileNotFoundError(f"{v} {side} {row}")
def cannot(side, row, nx, L, U):
    p = (np.arange(nx) + .5) * E.PC; return np.zeros(nx, bool) if row != "foot" else (p < END) | (p > L - END) | np.any([(p > a - UNIT) & (p < b + UNIT) for a, b in U[side]] + [np.zeros(nx, bool)], 0)
def seven(q, H, own, U):
    """q: E.features of one villa; own[side, row]: input 7. -> {row: {axis: (inputs, labels with -2 = cannot tell)}}"""
    c = E.columns(); out = {r: {} for r in USE}; assert q["x"][0].shape[-1] == len(c)
    for a in "xy":
        X, Y = q[a][0].copy(), q[a][1]; nx, ny = Y.shape; S, L = (H["DEPTH"], H["W"]) if a == "x" else (H["W"], H["DEPTH"]); at = (np.arange(ny) + .5) * E.DY; first = at <= S / 2; f0, f1 = E.AX[a]
        for r in USE:
            g = lambda s, nm: X[..., c.index(f"{s} {r} {nm}")]; no = np.isnan(g("near", "level")).all(1); assert not no[:-1].any(), f"row {r} missing"; X[no] = X[-2]
            def strength(s): o = first if s == "near" else ~first; d = np.where(o, at, S - at); st = np.where(o, H["DISTS"][f0], H["DISTS"][f1]); return g(s, "level") + 20 * np.log10((st + d) / st)[None]
            side = lambda z0, z1, o: np.where(o[None], z0[:, None], z1[:, None]); b = [cannot(s, r, nx, L, U) for s in (f0, f1)]; w = [np.where(np.isnan(own[s, r]), 0, own[s, r]) for s in (f0, f1)]; bad, farbad = side(*b, first), side(*b, ~first); s = strength("near"); s_ = np.where(bad, np.nan, s)
            cont = np.stack([np.nanmedian(np.where(np.isfinite(s_[max(0, i - 4):i + 5]).any(0), s_[max(0, i - 4):i + 5], -99.), 0) for i in range(nx)]); out[r][a] = (np.stack([s, g("near", "peak"), g("near", "phase pairs"), g("near", "loudest nearer"), np.where(farbad, np.nan, strength("far")), cont, side(*w, first)], -1), np.where(bad, -2, Y))
    return out
def fit(X, y, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier as HG
    k = (y == 1) | (y == 0) & (np.random.default_rng(seed).random(len(y)) < .5); return HG(max_iter=60, learning_rate=.1, max_leaf_nodes=4, min_samples_leaf=80, l2_regularization=10., early_stopping=False, monotonic_cst=UP, random_state=seed).fit(X[k], y[k], sample_weight=np.where(y[k] == 1, 1., 2.)), np.log((y[k] == 1).sum() / (2. * (y[k] == 0).sum()))
def learn(Tr): return {r: fit(np.concatenate([t[r][a][0].reshape(-1, 7) for t in Tr for a in "xy"]), np.concatenate([t[r][a][1].ravel() for t in Tr for a in "xy"])) for r in USE}
def chance(M, t):
    P = {}
    for a in "xy":
        lo = 0; can = 0
        for r in USE: (m, base), (X, y) = M[r], t[r][a]; p = m.predict_proba(X.reshape(-1, 7))[:, 1].reshape(y.shape).clip(1e-4, 1 - 1e-4); ok = y != -2; lo = lo + np.where(ok, np.log(p / (1 - p)) - base, 0); can = can + ok
        P[a] = np.where(can > 0, 1 / (1 + np.exp(-(lo + M[USE[0]][1]))), 0)
    return P
def selftest():
    """Invented houses, echoes put in by hand: the main row is blind behind a loud piece of outer wall, the foot row is blind at a unit and at the corners. Shows that the parts fit together, nothing about real scans."""
    c = E.columns(); T = []; H = dict(W=15., DEPTH=12., DISTS=dict(front=2., back=2., west=2., east=2.)); U = dict(front=[], back=[[6., 7.]], west=[], east=[]); hit = {}
    for k in range(3):
        rng = np.random.default_rng(k); q = {}; own = {(s, r): np.zeros(30 if s in ("front", "back") else 24) for s in ("front", "back", "west", "east") for r in USE}; own["back", "low"][20:24] = 10.
        for a, nx, S in (("x", 30, 12.), ("y", 24, 15.)):
            ny = int(S / E.DY); X = rng.normal(-55, 5, (nx, ny, len(c))); Y = np.zeros((nx, ny), np.int8)
            for j in rng.choice(np.arange(20, ny - 20, 20), 3, replace=False):
                Y[:, j - 8:j + 9] = -1; Y[:, j - 2:j + 3] = 1
                for r in USE:
                    for s in ("near", "far"): X[:, j - 2:j + 3, c.index(f"{s} {r} level")] += 25
            for r in USE: X[..., c.index(f"near {r} phase pairs")] = np.where(Y == 1, .9, .5); X[..., c.index(f"near {r} peak")] = np.where(Y == 1, 8, 0) + rng.normal(0, 3, Y.shape)
            X[-1] = np.nan; q[a] = (X, Y)
        T.append(seven(q, H, own, U))
    M = learn(T[:2]); P = chance(M, T[2])
    for a in "xy": y = T[2]["low"][a][1]; print(a, f"middle chance at walls {np.median(P[a][y == 1]):.2f}, empty places {np.median(P[a][y == 0]):.2f}")
    b = T[2]["foot"]["x"][1] == -2; print("foot row cannot tell, pieces seen from the back:", np.flatnonzero(b[:, -20]).tolist(), "| from the front:", np.flatnonzero(b[:, 20]).tolist()); assert np.flatnonzero(b[:, -20]).tolist() == [0, 1, 11, 12, 13, 14, 28, 29] or print("   check the list by hand"); assert all(np.isfinite(P[a]).all() for a in "xy"); print("selftest done, invented numbers only")
if __name__ == "__main__":
    if sys.argv[1] == "selftest": selftest(); sys.exit()
    assert sys.argv[1] == "score" and os.environ.get("FOOT_OK") == "1", "not before the lead's word (FOOT_OK=1)"
    prof, out, names = sys.argv[2], sys.argv[3], sys.argv[4:]; assert all(int(v[1:]) < 511 and not 400 <= int(v[1:]) <= 440 for v in names); import lines4 as Q, lines4_plan as W, lines4_close as C, lines4_two as R
    LIM = (.3, .5, .7, .8, .9, .95, .97, .98, .99, .995); D = {}
    for v in names: H = E.house(v); q = E.features(prof, v, H); H.pop("set", None); D[v] = (H, seven(q, H, {(s, r): own_wall(prof, v, s, r, q["x" if s in ("front", "back") else "y"][1].shape[0]) for s in ("front", "back", "west", "east") for r in USE}, units(v)))
    S, K = {}, {}
    for v in names:
        H = D[v][0]; p = chance(learn([D[u][1] for u in names if u != v]), D[v][1]); p = {a: np.where(np.array(H["zone"][a])[None], 0, p[a]).astype(np.float32) for a in "xy"}
        for t in LIM: w = W.solve(R.House(H["W"], H["DEPTH"]), p, t); S[v, t] = np.array([*map(float, Q.Y.score(w, H["T"])), C.twice(w)]); K[v, t] = w
    bad = lambda s: s[3] / max(s[2] - s[4], 1e-9); J = {}
    for t in LIM: s = sum(S[v, t] for v in names); print(f"limit {t}: shown {s[0] / s[1]:.3f}, wrong {bad(s):.3f}")
    for aim in (.05, .01): pk = {v: next((t for t in LIM if bad(sum(S[u, t] for u in names if u != v)) <= aim), LIM[-1]) for v in names}; s = sum(S[v, pk[v]] for v in names); print(f"LEFT OUT aim {aim}: shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({bad(s):.3f})"); J[f"small foot {aim}"] = {v: [pk[v], *map(float, S[v, pk[v]]), K[v, pk[v]]] for v in names}
    json.dump(J, open(out, "w"), default=float)
