"""Can a shut wooden door be told from plain wall by a dip at both edges? True wall lines are used, so this is the best case. Simulated.
For every ground door (shut or open) and for every free spot of the same wall: the echo at the two edges against the wall 0.3 to 0.8 m outside and the leaf inside, over the low antenna rows and both sides.
AUC: chance that a real shut door scores above a plain-wall spot of the same width (0.5 is luck). Usage: python doors4_shut.py <store>"""
import sys, pickle, glob
import numpy as np
from doors4_why import prof
LOW = (.35, .5, .65, 1.5, 1.65); HIGH = (2.3, 2.55, 2.67, 2.8)


def level(M, s, zs, o, n):
    """dB per row and 0.1 m step, NaN without a mark."""
    q = np.array([prof(M[s][z], o, n) for z in zs]); return np.where(q > 0, q, np.nan)


def clue(P, i, w):
    """[dip at the weaker-dipping edge, at the mean of both edges, leaf against wall] in dB, median over rows that see the wall; missing marks count as 12 dB down."""
    n = P.shape[1]; j = i + w
    if i < 9 or j > n - 9: return None
    ref = np.nanmedian(np.c_[P[:, i - 8:i - 2], P[:, j + 2:j + 8]], 1); ok = (np.isfinite(P[:, i - 8:i - 2]).mean(1) > .5) & (np.isfinite(P[:, j + 2:j + 8]).mean(1) > .5)
    if ok.sum() < 2: return None
    f = lambda a, b: np.nan_to_num(P[ok, a:b], nan=-99).clip(ref[ok, None] - 12, None).min(1) - ref[ok]; e0, e1 = f(i - 1, i + 2), f(j - 1, j + 2); mid = np.nan_to_num(np.nanmedian(P[ok, i + 2:j - 2], 1), nan=-99).clip(ref[ok] - 12) - ref[ok]
    return [-np.mean(np.maximum(e0, e1)), -np.mean(e0 + e1) / 2, -np.mean(mid), np.mean(np.minimum(-e0, -e1)) - max(-np.mean(mid), 0), float(np.std(e0) + np.std(e1))]


def auc(a, b): a, b = np.asarray(a), np.asarray(b); return float((a[:, None] > b[None]).mean() + .5 * (a[:, None] == b[None]).mean())


if __name__ == "__main__":
    np.seterr(all="ignore"); import warnings; warnings.filterwarnings("ignore"); D = []; N = []
    for p in sorted(glob.glob(sys.argv[1] + "/G*.pkl")):
        C = pickle.load(open(p, "rb")); T = C["truth"]["doors"]
        for name, ax, at, a, b in C["truth"]["walls"]:
            far = C["DEPTH"] if ax == "x" else C["W"]; n = int(np.ceil((C["W"] if ax == "x" else C["DEPTH"]) / .1)); own = [t for t in T if t["axis"] == ax and abs(t["at"] - at) < .01]
            for s in (("back",) if ax == "x" else ("west", "east")):
                o = at if s == "west" else far - at; q = [prof(np.concatenate([C["M0"][s][z] for z in LOW]), o + e, n).sum() for e in (-.1, -.05, 0, .05, .1)]; o += (-.1, -.05, 0, .05, .1)[int(np.argmax(q))]; P = level(C["M0"], s, LOW, o, n)
                for t in own:
                    c = clue(P, int(round(t["a"] / .1)), int(round((t["b"] - t["a"]) / .1)))
                    if c: D.append((C["villa"], s, t["shut"], (name, round(t["a"], 2)), c))
                for w in (10, 12, 14):
                    for i in range(int(a / .1) + 9, int(b / .1) - w - 9, 3):
                        if any(i * .1 < t["b"] + .4 and (i + w) * .1 > t["a"] - .4 for t in own) or any(abs(x[2] - i * .1) < .3 or abs(x[2] - (i + w) * .1) < .3 for x in C["truth"]["walls"] if x[1] != ax): continue
                        c = clue(P, i, w)
                        if c: N.append((C["villa"], s, None, name, c))
    names = ("weaker of the two edge dips", "mean edge dip", "leaf under wall", "edges beyond leaf", "row spread"); print(len({d[0] for d in D}), "villas,", sum(d[2] for d in D), "views of shut doors,", sum(not d[2] for d in D), "views of open ones,", len(N), "plain-wall spots")
    for k, nm in enumerate(names):
        a = [d[4][k] for d in D if d[2]]; o = [d[4][k] for d in D if not d[2]]; b = [d[4][k] for d in N]; print(f"{nm:30} shut median {np.median(a):5.1f}  open {np.median(o):5.1f}  plain {np.median(b):5.1f}   AUC shut {auc(a, b):.2f}  open {auc(o, b):.2f}")
    best = {}
    for d in D:
        if d[2]: best.setdefault((d[0], d[3]), []).append(d[4][0])
    two = [np.mean(v) for v in best.values() if len(v) > 1]; print("shut doors seen from both sides:", len(two), "median", np.round(np.median(two), 1) if two else None)
    X = np.array([d[4] for d in D if d[2]] + [d[4] for d in N]); y = np.r_[np.ones(sum(d[2] for d in D)), np.zeros(len(N))]; v = np.array([d[0] for d in D if d[2]] + [d[0] for d in N]); from things_fit import fit; Z = np.c_[np.ones(len(X)), (X - X.mean(0)) / X.std(0)]; p = np.zeros(len(y))
    for u in np.unique(v): p[v == u] = Z[v == u] @ fit(Z[v != u], y[v != u])
    print("all clues together, left-out villas: AUC", round(auc(p[y == 1], p[y == 0]), 2)); r = np.argsort(-p)
    for m in (10, 20, 40): print(f"  best {m} spots: {y[r[:m]].mean():.2f} are shut doors (share in the pool {y.mean():.2f})")
