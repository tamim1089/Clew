"""Doorways without a network: a fixed grammar (solid, doorway, solid) with a few measured numbers per candidate. Simulated.
A candidate is a middle and a width on a wall line. Per side that sees it: echo beside minus echo inside at three height bands (0.35 to 0.65, 1.50 to 2.00, 2.15 to 2.80 m), the same just behind the wall, the echo at the two frame edges, and how well the wall itself shows. Then
 way A: Gaussian model of the levels along the wall in solid, shut and open stretches, added over the stretch;
 way B: straight-line weights (logistic) on the measured numbers, no places or widths used;
 way C: B with the stated prior: width and distance to the wall's ends.
Each villa is judged by weights that never saw it. WALLS and ONLY as in doors5_wall.py.
Usage: python doors5_path.py <stack folder> <out.json> [folds]"""
import sys, os, glob, json, warnings
import numpy as np, doors5_ceiling as C, doors5_wall as D
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
TREES = os.environ.get("TREES") == "1"   # small trees in place of the straight-line weights
warnings.filterwarnings("ignore"); DU = D.DU; WID = (.75, .9, 1.05, 1.2, 1.5, 1.8); BAND = (slice(0, 3), slice(3, 7), slice(7, 12))


def curves(s):
    """(2 sides, 9 curves, n): at the line, in front, behind, each at 3 height bands, wide aperture, dB; and which sides see it."""
    X = s["X"][:, :72, :s["n"]].reshape(2, 2, 3, 12, s["n"]) * 12; return np.stack([X[:, 1, k, b].mean(1) for k in range(3) for b in BAND], 1), s["X"][:, 72, 0] > 0


def cands(s):
    """Rows of (middle, width) with their measured numbers."""
    Q, ok = curves(s); n = s["n"]; sides = np.flatnonzero(ok); M, F, P = [], [], []
    if not len(sides): return np.zeros((0, 2)), np.zeros((0, 26)), np.zeros((0, 4))
    c = np.concatenate([np.zeros((2, 9, 1)), np.cumsum(Q, 2)], 2); avg = lambda i, j: (c[:, :, j] - c[:, :, i]) / max(j - i, 1)
    for w in WID:
        k = int(round(w / DU))
        for i in range(0, n - k + 1, 2):
            j = i + k; l, r = max(i - 14, 0), min(j + 14, n); a, b = i - 2 - l, r - j - 2
            if max(a, b) < 5: continue
            fl = (avg(l, max(i - 2, l)) * max(a, 0) + avg(min(j + 2, r), r) * max(b, 0)) / (max(a, 0) + max(b, 0)); ins = avg(i + 2, j - 2); dip = fl - ins; ed = .5 * (avg(max(i - 2, 0), i + 2) + avg(j - 2, min(j + 2, n))) - .5 * (fl + ins); vis = np.clip(fl[:, :3], 0, 12) / 12
            f = np.concatenate([dip[:, :3], dip[:, 6:], ed[:, :2], dip[:, :3] * vis, fl[:, :1], (dip[:, :1] - dip[:, 2:3])], 1)[sides]; f = np.clip(f, -25, 25); F.append(np.concatenate([f.mean(0), f.min(0)])); m = s["u0"] + (i + j - 1) / 2 * DU; M.append((m, w)); e = sorted((m - w / 2 - s["a"], s["b"] - m - w / 2)); P.append((w, w * w, min(max(e[0], 0), 1.5), min(max(e[1], 0), 4.)))
    return np.array(M).reshape(-1, 2), np.array(F), np.array(P)


def label(s, M):
    y = np.zeros(len(M), int)
    for m, w, sh, _ in s["T"]: d = np.abs(M[:, 0] - m); y[(d < .6) & (y == 0)] = -1; y[(d < .13) & (np.abs(M[:, 1] - w) < .2)] = 2 if sh else 1
    return y


def pick(M, po, ps):
    p = 1 - (1 - po) * (1 - ps); out = []
    for i in np.argsort(-p):
        if p[i] < .001 or len(out) > 12: break
        if all(abs(M[i, 0] - q[1]) > (M[i, 1] + q[2]) / 2 for q in out): out.append((float(p[i]), float(M[i, 0]), float(M[i, 1]), float(ps[i] / (po[i] + ps[i] + 1e-9))))
    return out


def way_a(S, tr, te):
    """Levels taken off the line's own middle level, then a Gaussian per state; a stretch gains the sum of log ratios to solid, thinned to one sample per 0.25 m."""
    Z = {}; X = [[], [], []]
    for i in tr + te: Q, ok = curves(S[i]); Z[i] = Q - np.median(Q, 2, keepdims=True), ok
    for i in tr:
        s = S[i]; u = s["u0"] + np.arange(s["n"]) * DU; st = np.zeros(s["n"], int)
        for m, w, sh, _ in s["T"]: st[np.abs(u - m) < w / 2 + .15] = -1; st[np.abs(u - m) < w / 2 - .1] = 2 if sh else 1
        for j in np.flatnonzero(Z[i][1]):
            for k in range(3): X[k].append(Z[i][0][j][:, st == k].T)
    G = [(x.mean(0), np.linalg.inv(np.cov(x.T) + np.eye(9)), np.linalg.slogdet(np.cov(x.T) + np.eye(9))[1]) for x in (np.concatenate(x) for x in X)]; out = {}
    for i in te:
        s = S[i]; q, ok = Z[i]; L = np.zeros((3, s["n"]))
        for j in np.flatnonzero(ok):
            for k, (m, P, d) in enumerate(G): e = q[j].T - m; L[k] += -.5 * ((e @ P * e).sum(1) + d)
        R = np.concatenate([np.zeros((2, 1)), np.cumsum(np.clip(L[1:] - L[0], -4, 4), 1)], 1) / 5; M = []; o = []
        for w in WID:
            k = int(round(w / DU))
            for a in range(0, s["n"] - k + 1, 2): M.append((s["u0"] + (2 * a + k - 1) / 2 * DU, w)); o.append(R[:, a + k] - R[:, a])
        o = np.array(o).reshape(-1, 2) - 3; e = 1 / (1 + np.exp(-o)); out[i] = pick(np.array(M), e[:, 0], e[:, 1]) if len(M) else []
    return out


if __name__ == "__main__":
    V = {os.path.basename(p)[:-4]: C.Villa(p) for p in sorted(glob.glob(sys.argv[1] + "/G*.npz"))}; S = [s for v in V.values() for s in D.samples(v)]; vs = list(V); kf = int(sys.argv[3]) if len(sys.argv) > 3 else 9; K = [cands(s) for s in S]; Y = [label(s, k[0]) for s, k in zip(S, K)]; print(len(vs), "villas", len(S), "lines", "found walls" if D.WALLS else "TRUE walls", "candidates", sum(map(len, Y)), flush=True); R = {k: [[] for _ in S] for k in "ABC"}; W = []
    for f in range(kf):
        hold = set(vs[f::kf]); te = [i for i, s in enumerate(S) if s["v"] in hold]; tr = [i for i, s in enumerate(S) if s["v"] not in hold]
        for i, q in way_a(S, tr, te).items(): R["A"][i] = q
        y = np.concatenate([Y[i] for i in tr])
        for way in "BC":
            g = lambda i: K[i][1] if way == "B" else np.concatenate([K[i][1], K[i][2]], 1)
            X = np.concatenate([g(i) for i in tr if len(Y[i])]); mod = [(make_pipeline(StandardScaler(), LogisticRegression(C=.01, max_iter=400)) if not TREES else HGB(max_iter=100, learning_rate=.05, max_leaf_nodes=6, min_samples_leaf=60, l2_regularization=10., random_state=c)).fit(X[(y == 0) | (y == c)], y[(y == 0) | (y == c)] == c) for c in (1, 2)]
            if way == "B" and not TREES: W.append([m[-1].coef_[0] for m in mod])
            for i in te:
                if len(Y[i]): po, ps = [m.predict_proba(g(i))[:, 1] for m in mod]; R[way][i] = pick(K[i][0], po, ps)
    names = [] if TREES else [f"{a} {b}" for a in ("mean", "min") for b in ("dip low", "dip mid", "dip high", "behind low", "behind mid", "behind high", "edge low", "edge mid", "seen dip low", "seen dip mid", "seen dip high", "wall level", "low minus high")]
    for c, n in enumerate(("open", "shut") if W else ()): w = np.mean([x[c] for x in W], 0); print(n, "strongest weights", [(names[k], round(float(w[k]), 2)) for k in np.argsort(-np.abs(w))[:7]])
    only = os.environ.get("ONLY", "").split() or vs; k = [i for i, s in enumerate(S) if s["v"] in only]; S = [S[i] for i in k]; V = {v: V[v] for v in only}; print("judged on", len(only), "villas"); g = np.random.default_rng(1)
    for way in "ABC":
        P = [R[way][i] for i in k]
        for nm, P in ((way, P), (way + " chance", [[(p, s["a"] + g.random() * (s["b"] - s["a"]), w, sh) for p, m, w, sh in q] for s, q in zip(S, P)])):
            best = {}
            for th in sorted({q[0] for p in P for q in p}, reverse=True)[::3]:
                t = sum(D.score(P, S, V, th).values())
                if t[0] > 450: break
                for need in (.5, .6, .69, .76, .9):
                    if t[0] and t[1] / t[0] >= need and t[1] > best.get(need, [0])[0]: best[need] = [int(x) for x in (t[1], t[0], t[2], t[3], t[6])]
            print(nm, f"of {int(t[4])} open {int(t[5])} shut; at least this share right: [found, marks, open, shut, state right]", best, flush=True)
    json.dump({w: [dict(v=s["v"], axis=s["axis"], at=s["at"], a=s["a"], b=s["b"], marks=R[w][i]) for i, s in zip(k, S)] for w in R}, open(sys.argv[2], "w"))
