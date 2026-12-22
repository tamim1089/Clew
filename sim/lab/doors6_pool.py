"""Pools the doorway scores of doors6_wall.py over villas and draws villas again for the ranges. Simulated. Usage: python doors6_pool.py <villa.json> ..."""
import sys, json
import numpy as np
D = [json.load(open(p)) for p in sys.argv[1:]]; X = [np.array([c[4:] for c in d["cands"]], float).reshape(-1, 3) for d in D]; rng = np.random.default_rng(0)
def tells(X, j, c):
    X = np.concatenate(X); X = X[np.isfinite(X[:, j])]; a, b = X[X[:, 2] == c, j], np.sort(X[X[:, 2] == -1, j]); return np.nan if not len(a) or not len(b) else float((.5 * (np.searchsorted(b, a) + np.searchsorted(b, a, "right")) / len(b)).mean())
for d, x in zip(D, X): print(d["villa"], "open", sum(not q["shut"] for q in d["doors"]), "shut", sum(q["shut"] for q in d["doors"]), "cannot tell", d["blind"], "| low alone", [round(tells([x], 0, c), 2) for c in (1, 2)], "low over top", [round(tells([x], 1, c), 2) for c in (1, 2)])
for j, n in enumerate(("LOW ROWS ALONE (main)", "low over top (second)")):
    for c, m in ((1, "open"), (2, "shut")): B = [tells([X[i] for i in rng.integers(len(X), size=len(X))], j, c) for _ in range(1000)]; print(n, m, round(tells(X, j, c), 2), "range over villas", np.nanpercentile(B, (2.5, 97.5)).round(2).tolist())
