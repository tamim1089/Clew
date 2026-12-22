"""What does a guess WITHOUT radar reach for the inner walls? It knows the outline, outer windows and doors, garden wall gaps and neighbours, and the habits of the house generator (learned on G600 to G699), and is scored on G700 to G799. Those numbers are never scanned or scored for the radar. Made-up houses of villa_real.py; no radar data anywhere.
Chance of a wall within 0.3 m for every 0.5 m piece at every 0.1 m across; then pieces drawn from the best chance down, none within 0.6 m of a stronger one. Counting: tidy.score (0.3 m across, 0.3 m at the ends), metres of real wall shown, metres drawn wrong. Both floors.
Usage: python guess_walls.py [out npz]"""
import os, sys, numpy as np, json; sys.path[:0] = ["sim", "sim/lab"]; import villa_gen as G; from tidy import score; from sklearn.ensemble import HistGradientBoostingClassifier as HG
W, PC, DY, F1 = 15., .5, .1, 3.5; LEARN, TEST = range(600, 700), range(700, 800); SIDES = ("front", "west", "east", "back"); NAME = dict(front="facade", back="back", west="west", east="east")
def make(n): assert 600 <= n <= 799, "only numbers that are never scanned"; return G.make(n)
def truth(v, fl): return {a: [[w["at"], [[w["a"], w["b"]]]] for w in v["WALLS"][4:] if w["axis"] == a and w["z"][0] == fl * F1] for a in "xy"}          # walls count whole, over the doors too, as in the radar score
def opening(v, side, fl): O = v["OUT"]; n = NAME[side]; return sorted([q[0], q[1]] for q in O["windows"][n] if (q[2] > F1) == bool(fl)), sorted([q[0], q[1]] for q in O["doors"][n]) if fl == 0 else []
def near(at, L):                                       # signed distance to the nearest opening (negative inside), distance to the nearest edge on each side, width of the wall between openings there
    if not L: return np.stack([np.full(len(at), 9.)] * 4, 1)
    L = np.array(L); d = np.where((at[:, None] > L[:, 0]) & (at[:, None] < L[:, 1]), -np.minimum(at[:, None] - L[:, 0], L[:, 1] - at[:, None]), np.minimum(abs(at[:, None] - L[:, 0]), abs(at[:, None] - L[:, 1]))).min(1); lo = np.array([min([a - e for _, e in L if e <= a] or [9.]) for a in at]); hi = np.array([min([s - a for s, _ in L if s >= a] or [9.]) for a in at]); return np.stack([d, lo, hi, lo + hi], 1)
def grid(v, fl, a):
    D = v["OUT"]["depth"]; long, wide = (W, D) if a == "x" else (D, W); at = np.arange(.4, wide - .35, DY); p = (np.arange(int(np.ceil(long / PC))) + .5) * PC; O = v["OUT"]; ends, faces = (("west", "east"), ("front", "back")) if a == "x" else (("front", "back"), ("west", "east")); A = []; B = []
    for s in ends: w, d = opening(v, s, fl); A += [near(at, w), near(at, d), np.full((len(at), 1), len(w))]
    for s in faces: w, d = opening(v, s, fl); B += [near(p, w), near(p, d)]
    A = np.concatenate([np.stack([at, wide - at, np.minimum(at, wide - at)], 1), *A], 1); B = np.concatenate([np.stack([p, long - p, np.minimum(p, long - p)], 1), *B], 1); g = np.array([fl, a == "x", D, *[O["gap"][s] for s in SIDES], *[s in O["neighbours"] for s in SIDES[1:]]], float)
    X = np.concatenate([np.repeat(A[None], len(p), 0), np.repeat(B[:, None], len(at), 1), np.broadcast_to(g, (len(p), len(at), len(g)))], -1).astype(np.float32); Y = np.zeros((len(p), len(at)), bool)
    for t, sp in truth(v, fl)[a]: Y |= (abs(at - t) <= .3)[None] & np.array([any(q >= s - .05 and q <= e + .05 for s, e in sp) for q in p])[:, None]
    return X, Y, at, p
def draw(P, at, p, long):                             # [chance, across, from, to], strongest first, one within 0.6 m
    R = []
    for i in range(len(p)):
        c = P[i].copy()
        while c.max() > .02: j = int(c.argmax()); R.append((c[j], at[j], p[i] - PC / 2, min(p[i] + PC / 2, long))); c[abs(at - at[j]) < .6] = 0
    return R
if __name__ == "__main__":
    rng = np.random.default_rng(0); X, Y = [], []
    for n in LEARN:
        v = make(n)
        for fl in (0, 1):
            for a in "xy": x, y, *_ = grid(v, fl, a); k = rng.random(y.shape) < .3; X.append(x[k]); Y.append(y[k])
    X, Y = np.concatenate(X), np.concatenate(Y); print("learn pieces", X.shape, "share within 0.3 m of a wall", round(Y.mean(), 3), flush=True)
    M = [HG(max_iter=250, learning_rate=.05, max_leaf_nodes=15, min_samples_leaf=400, l2_regularization=20., max_features=.3, early_stopping=False, random_state=s).fit(X, Y) for s in range(3)]
    H = []
    for n in TEST:
        v = make(n)
        for fl in (0, 1):
            T = truth(v, fl); R = {}
            for a in "xy": x, y, at, p = grid(v, fl, a); R[a] = draw(np.mean([m.predict_proba(x.reshape(-1, x.shape[-1]))[:, 1] for m in M], 0).reshape(y.shape), at, p, W if a == "x" else v["OUT"]["depth"])
            H.append((n, fl, T, R))
    c = np.sort(np.concatenate([[q[0] for q in R[a]] for *_, R in H for a in "xy"]))[::-1]; true = sum(score(dict(x=[], y=[]), T)[1] for _, _, T, _ in H); print(f"test: {len(TEST)} houses, {true:.0f} m of inner wall, both floors. Best chance anywhere {c[0]:.2f}")
    def at_(th): return np.array([score({a: [[q[1], q[2], q[3], 1] for q in R[a] if q[0] >= th] for a in "xy"}, T) for _, _, T, R in H])
    TH = sorted({float(c[min(int(k), len(c) - 1)]) for k in np.geomspace(1, len(c), 60)}, reverse=True); C = []
    for th in TH: s = at_(th); q = s.sum(0); C.append((th, q[0] / q[1], q[2] / q[1], q[3] / max(q[2], 1e-9), q[2])); 
    print(" chance   shown  drawn/real  wrong")
    for r in C[::3]: print("  %.3f   %.4f   %.4f   %.3f   (%.0f m drawn)" % r)
    for lim in (.01, .05): k = [r for r in C if r[3] <= lim and r[4] > 0]; print(f"at most {lim:.0%} wrong, limit picked ON THE TEST HOUSES (kindest to the guess): shown", f"{max(r[1] for r in k):.4f}" if k else "nothing can be drawn")
    k = min(C, key=lambda r: abs(r[2] - .15)); print(f"drawing 15 % of the metres: shown {k[1]:.3f}, wrong {k[3]:.3f} (drawn {k[2]:.3f})")
    b = at_(k[0]); rs = np.random.default_rng(1); w = [(lambda q: (q[0] / q[1], q[3] / q[2]))(b.reshape(-1, 2, 4).sum(1)[rs.integers(0, 100, 100)].sum(0)) for _ in range(500)]; print("   90 %% range over houses: shown %.3f to %.3f, wrong %.3f to %.3f" % (*np.percentile([q[0] for q in w], (5, 95)), *np.percentile([q[1] for q in w], (5, 95))))
    for fl, nm in ((0, "ground floor"), (1, "upper floor")): q = b[fl::2].sum(0); print(f"   {nm}: shown {q[0] / q[1]:.3f}, wrong {q[3] / q[2]:.3f}, drawn {q[2] / q[1]:.3f} of {q[1]:.0f} m")
    json.dump(C, open("results/oneside/guess_walls.json", "w"))
