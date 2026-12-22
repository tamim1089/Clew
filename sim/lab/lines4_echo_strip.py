"""Test 2 and 3 of 2026-12-22, wall rule on G502 to G505, simulated, plain profiles, no band inputs. Definitions stand in walls.md before the first run.
  strip   CEILING, learned on the three other villas AND on the scored villa without the 1 m strip of depth being scored (0.4 m more on both sides left out). No depth inputs. With the control: all walls moved to a wrong depth.
  small   six physical inputs, each in one direction only, 60 trees of 4 leaves, one pass; with 5 draws of whole walls.
Usage: python lines4_echo_strip.py <folder of features> <out json> strip|small"""
import sys; fo, out, job = sys.argv[1:4]; sys.argv = [sys.argv[0], fo, out, "none"]
from lines4_echo_curve_lib import *
from scipy.ndimage import median_filter
c = [n for n in E.columns() if not n.endswith(E.BAND)]; assert len(c) == D["G502"][1]["x"][0].shape[-1]; geo = np.array([n.split(" ", 1)[1] in ("own depth", "to garden copy", "to neighbour copy") for n in c]); tr = {v: tuple(others(v)) for v in NAMES4}
def strips(D, name):
    N = {v: (H, {a: (q[a][0][..., ~geo], *q[a][1:]) for a in "xy"}) for v, (H, q) in D.items()}; base = Run(N); P = {}
    for v in NAMES4:
        H, q = N[v]; flat = lambda z: z.reshape(-1, z.shape[-1]); oth = [N[u][1] for u in tr[v]]; K = int(np.ceil(max(q[a][1].shape[1] for a in "xy") * E.DY))
        def rows(k, a): n, ny = q[a][1].shape; at = (np.arange(ny) + .5) * E.DY; return np.broadcast_to((at < k - .4) | (at > k + 1.4), (n, ny)), (at >= k) & (at < k + 1)
        def strip_run(Lo, qv, seed):
            """Chances of villa v, every strip from a model that did not see it"""
            p = {a: np.zeros(q[a][1].shape) for a in "xy"}; X0, y0 = np.concatenate([flat(l[a][0]) for l in Lo for a in "xy"]), np.concatenate([l[a][1].ravel() for l in Lo for a in "xy"])
            for k in range(K):
                m = {a: rows(k, a) for a in "xy"}; M = E.fit(np.concatenate([X0] + [qv[a][0][m[a][0]] for a in "xy"]), np.concatenate([y0] + [q[a][1][m[a][0]] for a in "xy"]), seed)
                for a in "xy":
                    j = m[a][1]
                    if j.any(): p[a][:, j] = M.predict_proba(flat(qv[a][0][:, j]))[:, 1].reshape(-1, j.sum())
            return p
        p1 = strip_run(oth, q, 0); S = [E.second(N[u][1], base.one(tuple(w for w in tr[v] if w != u), u), N[u][0]) for u in tr[v]]; P[v] = (v, strip_run(S, E.second(q, p1, H), 0)); print(f"   {name} {v} done, {time.time() - t0:.0f} s", flush=True)
    return report(name, P, N, True)
def six(v):
    H, q = D[v]; n = {}
    for a in "xy":
        X = q[a][0].copy(); no = np.isnan(X[:, 0, c.index("near high level")]); assert no[:-1].sum() == 0; X[no] = X[-2]      # last half metre of the house without a place of the walk: takes its neighbour's values
        ny = X.shape[1]; S = H["DEPTH"] if a == "x" else H["W"]; at = (np.arange(ny) + .5) * E.DY; first = at <= S / 2; f0, f1 = E.AX[a]; g = lambda side, nm: .5 * (X[..., c.index(f"{side} low {nm}")] + X[..., c.index(f"{side} high {nm}")])
        def strength(side): o = first if side == "near" else ~first; d = np.where(o, at, S - at); s = np.where(o, H["DISTS"][f0], H["DISTS"][f1]); return g(side, "level") + 20 * np.log10((s + d) / s)[None]
        s = strength("near"); n[a] = (np.stack([s, g("near", "peak"), g("near", "phase pairs"), g("near", "loudest nearer"), strength("far"), median_filter(s, size=(9, 1), mode="nearest")], -1), *q[a][1:]); assert np.isfinite(n[a][0]).all()
    return H, n
def small_fit(X, y, seed=0):
    from sklearn.ensemble import HistGradientBoostingClassifier as HG
    k = (y == 1) | (y == 0) & (np.random.default_rng(seed).random(len(y)) < .5); return HG(max_iter=60, learning_rate=.1, max_leaf_nodes=4, min_samples_leaf=80, l2_regularization=10., early_stopping=False, monotonic_cst=[1, 1, 1, -1, 1, 1], random_state=seed).fit(X[k], y[k], sample_weight=np.where(y[k] == 1, 1., 2.))
if job == "strip":
    print("LEARNED ON THE SCORED VILLA TOO, WITHOUT THE STRIP BEING SCORED: CEILING ONLY"); strips(D, "strip left out"); strips(moved(D, np.random.default_rng(90)), "CONTROL, walls moved")
else:
    E.fit = small_fit; N = {v: six(v) for v in NAMES4}; r = Run(N); P = {v: (v, r.one(tr[v], v)) for v in NAMES4}; report("small rule", P, N, True); A = []
    for v in NAMES4: X, y = np.concatenate([N[v][1][a][0].reshape(-1, 6) for a in "xy"]), np.concatenate([N[v][1][a][1].ravel() for a in "xy"]); print(f"   {v} middle of the six inputs, wall {np.round(np.median(X[y == 1], 0), 2).tolist()}, empty {np.round(np.median(X[y == 0], 0), 2).tolist()}") if v == "G502" else None
    for k in range(5): rng = np.random.default_rng(900 + k); r = Run(N, {v: draw(v, rng) for v in NAMES4}); A.append(report(f"small rule, draw {k}", {v: (v, r.one(tr[v], v)) for v in NAMES4}, N))
    for aim in (.05, .01): q = np.array([a[aim] for a in A]); print(f"SCATTER small rule aim {aim}, 5 draws: shown mean {q[:, 0].mean():.3f}, sd {q[:, 0].std(ddof=1):.3f}, {q[:, 0].min():.3f} to {q[:, 0].max():.3f} | wrong mean {q[:, 1].mean():.3f}, sd {q[:, 1].std(ddof=1):.3f}, {q[:, 1].min():.3f} to {q[:, 1].max():.3f}")
json.dump(J, open(out, "w"), default=float); print(f"{time.time() - t0:.0f} s")
