"""Every drawn line that stands at a copy depth of a nearer drawn wall: its level against the level a copy should have (dB, simulated).
Expected: q + g (or n): level(q) + level(g) - level(outer wall) + 6 (two ways round). 2q: 2 level(q) - level(outer wall) (+ loss inside).
Usage: VILLA=G102 HARD=1 python echo5_level.py <plan.npz> <unmasked soft maps> [garden m, neighbour m]"""
import os, sys, json, numpy as np, villa as V
z = np.load(sys.argv[1]); m = json.loads(str(z["meta"])); old = [float(q) for q in sys.argv[3:5]]; W, DEP = float(m["W"]), float(m["DEPTH"]); C = .20 * (3.5 ** .5 - 1); vil = os.environ["VILLA"]
g = {s: old[0] if old else V.GAPS[s] for s in ("west", "east", "back", "front")}; nb = {s: 0 if s == "front" else (old[1] if old else V.OUT["neighbours"].get(s, {}).get("d", 0)) for s in g}
own = lambda s, t: t if s in ("front", "west") else (DEP if s == "back" else W) - t


def level(M, y, a, b, w=.13):
    """Mean over the walk (0.25 m steps) of the strongest mark near depth y; -60 where there is none"""
    k = np.abs(M[:, 1] - y) < w; u = np.floor((M[k, 0] - a) / .25).astype(int); v = M[k, 3] * 60 - 60; n = max(1, int((b - a) / .25)); o = np.full(n, -60.0); ok = (u >= 0) & (u < n); np.maximum.at(o, u[ok], v[ok]); return float(np.median(o))


for ax, pair in dict(x=("front", "back"), y=("west", "east")).items():
    P = z[ax]
    if not len(P): continue
    k = np.round(P[:, 1] / .25); L = []
    for q in np.unique(k):
        r = P[k == q]; a, b = np.percentile(r[:, 0], (2, 98)); L.append((float(np.median(r[:, 1])), a, b)) if len(np.unique(np.round(r[:, 0] / .05))) > 20 else None
    for s in pair:
        f = f"{sys.argv[2]}/spray_{vil}_h_{s}_cf0.3_rep.bin"
        if not os.path.exists(f): continue
        M = np.fromfile(f, np.float32).reshape(-1, 5)
        for t, a, b in L:
            y = own(s, t); me = level(M, y, a, b); true = any(abs(t - at) <= .3 and sum(max(0, min(b, d) - max(a, c)) for c, d in sp) > .5 * (b - a) for at, sp in m["T"][ax]); why = []
            for t2, a2, b2 in L:
                q = own(s, t2); lo, hi = max(a, a2), min(b, b2)
                if q < .6 or q > y - .3 or hi - lo < .5 * (b - a): continue
                o = level(M, 0, lo, hi); lq = level(M, q, lo, hi)
                for nm, d, e in [("2q", 2 * q, 2 * lq - o), ("q+g", q + g[s], lq + level(M, g[s], lo, hi) - o + 6)] + ([("q+n", q + nb[s], lq + level(M, nb[s], lo, hi) - o + 6)] if nb[s] else []):
                    if min(abs(y - d), abs(y - d + C), abs(y - d - C)) < .13: why.append((nm, round(q, 2), round(me - e, 1)))
            if why: print(vil, s, "TRUE " if true else "FALSE", f"depth {y:.2f}, {b - a:.1f} m, level {me:.0f} dB; copy of, and dB above the expected copy:", why)
