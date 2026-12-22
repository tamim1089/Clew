"""Doorways in the found walls: a stretch 0.8 to 1.3 m wide where the wall is weak or gone at foot height but normal above the door opening. Clues per candidate, logistic score, checked on left-out villas. Simulated.
Usage: VILLA=G41 ... python doors_fit.py clues <street> <strict> <soft>;   python doors_fit.py fit <file> [out.json]"""
import sys, os, json
import numpy as np, things_fit as TF
NAMES = ("foot weaker than beside, dB", "foot marks missing", "top weaker than beside, dB", "own depth", "walls between", "furniture in front", "width", "sharp edges", "second side agrees", "distance to wall end")


def profile(d, own, n, tol=.12):
    """Strongest mark per 0.1 m step along a line at one depth, dB below the strongest echo of the scan (-60 when there is none)."""
    k = np.abs(d[:, 1] - own) < tol; p = np.full(n, 0.0); i = (d[k, 0] / .1).astype(int).clip(0, n - 1); np.maximum.at(p, i, d[k, 3]); return p * 60


ROW = os.environ.get("ROW", "foot")          # "foot": 0.35 to 0.65 m; "door": the extra scan at 1.3 to 1.6 m; "2.0": the 2.0 m row of the plain scan, just under the door tops


def low(rd, s):
    if ROW != "2.0": return rd(s + ROW)
    d = rd(s); return None if d is None else d[np.abs(d[:, 2] - 2.0) < .03]


def candidates(D, soft, blocks):
    import lines as L
    P, A = L.P, L.A; out = []; v = os.environ["VILLA"]
    rd = lambda s: np.fromfile(f"{soft}/spray_{v}_h_{s}_cf0.3_rep.bin", np.float32).reshape(-1, 5) if os.path.exists(f"{soft}/spray_{v}_h_{s}_cf0.3_rep.bin") else None
    for ax, sides in dict(x=("back",), y=("west", "east")).items():
        m = D[ax]; end = A.W if ax == "x" else A.DEPTH; far = A.DEPTH if ax == "x" else A.W; n = int(np.ceil(end / .1)); S = {s: (L.undo(f, s, D), L.undo(t, s, D)) for s in sides if (f := low(rd, s)) is not None and (t := rd(s)) is not None}; S = {s: (f, t[t[:, 2] > 2.25]) for s, (f, t) in S.items()}
        ats = []
        for a in sorted(np.unique(np.round(m[:, 1], 2)), key=lambda q: -np.sum(np.abs(m[:, 1] - q) < .1)) if len(m) else []:
            if all(abs(a - b) > .3 for b in ats): ats.append(a)
        for at in ats:
            w = np.zeros(n, bool); w[(m[np.abs(m[:, 1] - at) < .15, 0] / .1).astype(int).clip(0, n - 1)] = True
            for i in range(1, n - 1): w[i] |= w[i - 1] and w[i + 1]
            C = {}
            for s, (f, t) in S.items():
                o = at if s == "west" else far - at; foot = np.maximum(profile(f, o, n), 0); top = np.maximum(profile(t, o, n), 0); h = P.along(s, m); front = [round(q, 1) for q in np.unique(np.round(h[h[:, 1] < o - .35, 1], 1))]; nw = len([q for i, q in enumerate(front) if i == 0 or q - front[i - 1] > .25]); best = []
                for wd in (8, 10, 12):
                    for i in range(3, n - wd - 3):
                        if w[max(0, i - 6):i + wd + 6].mean() < .85: continue
                        b = np.r_[foot[max(0, i - 8):i - 1], foot[i + wd + 1:i + wd + 8]]; tb = np.r_[top[max(0, i - 8):i - 1], top[i + wd + 1:i + wd + 8]]; a = foot[i:i + wd]
                        if (b > 0).mean() < .5: continue
                        ref = np.median(b[b > 0]); ins = np.median(a); fr = any((min(z[1], (i + wd) * .1) - max(z[0], i * .1) > .2 and (z[3] < at - .1 if s != "back" else z[2] > at + .1) and s != "x") if ax == "x" else (min(z[3], (i + wd) * .1) - max(z[2], i * .1) > .2 and (z[1] < at - .1 if s == "west" else z[0] > at + .1)) for z in blocks)
                        x = [float(ref - ins), float((a == 0).mean()), float(np.median(tb) - np.median(top[i:i + wd])), float(o), float(nw), float(fr), wd / 10, float(ref - max(foot[i], foot[i + wd - 1])), 0.0, float(min(i, n - i - wd) / 10)]; best.append((x[0] + 10 * x[1] - .5 * abs(x[2]) - .1 * abs(wd - 10), i, wd, x))
                best.sort(key=lambda q: -q[0]); keep = []
                for q in best:
                    if q[0] < 3 or len(keep) >= 6: break
                    if all(q[1] >= k[1] + k[2] + 2 or q[1] + q[2] + 2 <= k[1] for k in keep): keep.append(q)
                C[s] = keep
            for s in C:
                for q in C[s]:
                    q[3][8] = float(any(min(q[1] + q[2], k[1] + k[2]) - max(q[1], k[1]) > 4 for t in C if t != s for k in C[t])); out.append(dict(gap=[ax, round(float(at), 2), round(q[1] * .1, 2), round((q[1] + q[2]) * .1, 2)], side=s, x=q[3]))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "clues":
        import lines as L, doors as DR
        D = L.plan(*sys.argv[2:5], L.TH, 0); K = json.load(open(os.path.join(os.path.dirname(L.BACK), "things.json"))); B = []
        for f in TF.clues(D, sys.argv[4], sys.argv[3], sys.argv[2]):
            if 1 / (1 + np.exp(-np.dot(K["w"], np.r_[1, (np.array(f["x"]) - K["mu"]) / K["sd"]]))) > .5: B.append(f["box"])
        T = [(w["axis"], w["at"], d[0], d[1]) for w in L.H.V.WALLS if w["name"].startswith("g_") for d in w["doors"]]
        for c in candidates(D, sys.argv[4], B): g = c["gap"]; hit = [i for i, t in enumerate(T) if t[0] == g[0] and abs(t[1] - g[1]) < .35 and abs((t[2] + t[3]) / 2 - (g[2] + g[3]) / 2) < .5]; print(json.dumps(dict(villa=os.environ["VILLA"], ok=int(bool(hit)), hit=hit, n=len(T), **c)))
    else:
        TF.NAMES = NAMES; sys.argv[0] = "things_fit"; R = [json.loads(l) for l in open(sys.argv[2])]; X = np.array([r["x"] for r in R]); y = np.array([r["ok"] for r in R]); mu, sd = X.mean(0), X.std(0) + 1e-9; Z = np.c_[np.ones(len(X)), (X - mu) / sd]; v = np.array([r["villa"] for r in R]); p = np.zeros(len(y))
        for u in np.unique(v): w = TF.fit(Z[v != u], y[v != u]); p[v == u] = 1 / (1 + np.exp(-Z[v == u] @ w))
        W = TF.fit(Z, y); print(len(R), "candidates,", y.sum(), "right,", len(np.unique(v)), "villas; weights", {n: round(float(q), 2) for n, q in zip(NAMES, W[1:])}); N = sum({r["villa"]: r["n"] for r in R}.values())
        for t in (.2, .3, .4, .5, .6, .7): k = p > t; print(f"left-out villas, score over {t}: {k.sum()} doorways marked, right {y[k].mean() if k.any() else 0:.2f}, doors found {len({(r['villa'], h) for r, q in zip(R, k) if q for h in r['hit']})} of {N}")
        if len(sys.argv) > 3: json.dump(dict(mu=mu.tolist(), sd=sd.tolist(), w=W.tolist(), names=NAMES), open(sys.argv[3], "w"))
