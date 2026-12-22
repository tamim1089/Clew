"""Which faces of things.py are furniture: clues per face, then a logistic score fitted on practice villas and checked on villas left out. Simulated.
Usage: VILLA=G41 ... python things_fit.py clues <street> <strict> <soft>  -> one JSON line per face;   python things_fit.py fit <file of lines> [out.json]"""
import sys, os, json
import numpy as np
NAMES = ("evidence", "strength", "own depth", "width", "wall behind", "walls between", "hits at all heights", "old blob here", "seen from two sides", "near a wall")


def clues(D, soft, strict, front):
    import things as T, furniture as FU, lines as L
    P, A = T.P, T.A; B = FU.blobs(front, strict); out = []; GR = {s: T.grids(soft, s, D) for s in T.SIDES}; DT = {}
    for s in T.SIDES:
        f = f"{soft}/spray_{os.environ['VILLA']}_h_{s}foot_cf0.3_rep.bin"
        if os.path.exists(f): d = np.fromfile(f, np.float32).reshape(-1, 5); DT[s] = L.undo(d, s, D)
    F = T.faces(soft, D, 15.0, 0.4)
    for f in F:
        b, s, o = f["box"], f["side"], f["own"]; a0, b0 = (b[0], b[1]) if s == "back" else (b[2], b[3]); m = D["x" if s == "back" else "y"]; h = P.along(s, m) if len(m) else np.zeros((0, 2)); mid = (a0 + b0) / 2
        w = np.unique(np.round(h[np.abs(h[:, 0] - mid) < .3, 1], 1)); w = w[np.r_[True, np.diff(w) > .25]] if len(w) else w; d = DT[s]; k = (d[:, 0] > a0) & (d[:, 0] < b0) & (np.abs(d[:, 1] - o) < .1); c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)
        g = [G[int(a0 / .1):int(b0 / .1) + 1, max(int(o / .05) - 1, 0):int(o / .05) + 2].any(1).mean() for G in GR[s].values()]; two = 0
        for q in T.SIDES:                                                             # another side has marks round the same spot
            if q == s or GR[q] is None: continue
            p = P.along(q, P.along(q, np.array([[0., 0.]]))) if 0 else None; al, ac = (c[0], c[1]) if q == "back" else (c[1], c[0]); own = (A.DEPTH - ac) if q == "back" else (A.W - ac if q == "east" else ac)
            e = [G[max(int((al - .4) / .1), 0):int((al + .4) / .1) + 1, max(int((own - .5) / .05), 0):int((own + .5) / .05)] for G in GR[q].values()]; two = max(two, float(np.mean([x.any(1).mean() if x.size else 0 for x in e])))
        gx = min([abs(o - q) for q in w] + [9]); old = max([0] + [float(min(b[1], z["box"][1] + .3) - max(b[0], z["box"][0] - .3) > 0 and min(b[3], z["box"][3] + .3) - max(b[2], z["box"][2] - .3) > 0) for z in B])
        out.append(dict(box=b, side=s, ev=f["ev"], x=[float(np.log(f["ev"])), float(np.median(d[k, 3])) if k.any() else 0, o, b0 - a0, float((w > o + .3).any()), float((w < o - .3).sum()), float(np.min(g)), old, two, float(gx < .9)]))
    return out


def fit(X, y, lam=1.0, n=60):
    w = np.zeros(X.shape[1])
    for _ in range(n): p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (p - y) + lam * np.r_[0, w[1:]]; H = (X * (p * (1 - p))[:, None]).T @ X + lam * np.eye(len(w)); w -= np.linalg.solve(H, g)
    return w


if __name__ == "__main__":
    if sys.argv[1] == "clues":
        import lines as L, furniture as FU
        D = L.plan(*sys.argv[2:5], L.TH, 0); F = [f for f in FU.V.FURNITURE if "door" not in f["name"] and f["box"][4] < 1.0 and f["box"][5] < 3.0 and f["box"][2] > 0 and f["box"][5] - f["box"][4] > 0.1]; near = lambda x, y, b: float(np.hypot(max(b[0] - x, x - b[1], 0), max(b[2] - y, y - b[3], 0)))
        for f in clues(D, sys.argv[4], sys.argv[3], sys.argv[2]): b = f["box"]; c = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2); hit = [i for i, q in enumerate(F) if near(*c, q["box"]) < .4]; print(json.dumps(dict(villa=os.environ["VILLA"], ok=int(bool(hit)), hit=hit, n=len(F), **f)))
    else:
        R = [json.loads(l) for l in open(sys.argv[2])]; X = np.array([r["x"] for r in R]); y = np.array([r["ok"] for r in R]); mu, sd = X.mean(0), X.std(0) + 1e-9; Z = np.c_[np.ones(len(X)), (X - mu) / sd]; v = np.array([r["villa"] for r in R]); p = np.zeros(len(y))
        for u in np.unique(v): w = fit(Z[v != u], y[v != u]); p[v == u] = 1 / (1 + np.exp(-Z[v == u] @ w))
        W = fit(Z, y); print(len(R), "faces,", y.sum(), "right,", len(np.unique(v)), "villas; weights", {n: round(float(q), 2) for n, q in zip(NAMES, W[1:])}); N = sum({r["villa"]: r["n"] for r in R}.values())
        for t in (.3, .4, .5, .6, .7, .8): k = p > t; print(f"left-out villas, score over {t}: {k.sum()} faces, right {y[k].mean() if k.any() else 0:.2f}, pieces found {len({(r['villa'], h) for r, q in zip(R, k) if q for h in r['hit']})} of {N}")
        if len(sys.argv) > 3: json.dump(dict(mu=mu.tolist(), sd=sd.tolist(), w=W.tolist(), names=NAMES), open(sys.argv[3], "w"))
