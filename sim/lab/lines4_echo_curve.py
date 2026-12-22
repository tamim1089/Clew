"""How far can the frozen raw echo rule (lines4_echo.py) go? Simulated, plain profiles, no band inputs, aim 0.05 and 0.01. Imports the frozen rule and changes nothing in it.
  ceiling   LEARNED ON THE ANSWER, CEILING ONLY: learns on the four villas it is scored on. With the control: same, but every wall (labels and truth) moved 1.5 to 4 m in depth, so there is nothing real to learn: what it still shows is learned by heart.
  curve     learns on 1, 2 or 3 of the other villas, all combinations
  scatter N learns on the three others, N times, whole walls and 0.5 m deep empty strips drawn anew with putting back
Limit: chosen on the other scored villas, as in the frozen rule (ceiling: also on all four). Usage: python lines4_echo_curve.py <folder of features> <out json> ceiling|curve|scatter [N]"""
import sys, os, json, itertools, time; os.environ.pop("WITH_BAND", None); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, lines4_echo as E, lines4 as Q, lines4_plan as W, lines4_close as C, lines4_two as R
NAMES4 = ["G502", "G503", "G504", "G505"]; LIM = (.3, .5, .7, .8, .9, .95, .97, .98, .99, .995); fo, out, what = sys.argv[1:4]; t0 = time.time()
D = {v: E.load(fo, v) for v in NAMES4}; seen = np.all([np.isfinite(D[v][1]["x"][0]).any((0, 1)) & np.isfinite(D[v][1]["y"][0]).any((0, 1)) for v in NAMES4], 0)
for v in NAMES4:
    for a in "xy": D[v][1][a][0][..., ~seen] = np.nan
def draw(v, rng):
    """Row numbers per direction: whole walls and whole empty strips drawn anew"""
    r = {}
    for a in "xy":
        Y = D[v][1][a][1]; n, ny = Y.shape; has = (Y == 1).any(0); num = np.arange(n * ny).reshape(n, ny); cut = np.flatnonzero(np.diff(np.r_[False, has, False].astype(int))); walls = [np.arange(b, e) for b, e in zip(cut[::2], cut[1::2])]; rest = np.flatnonzero(~has); strips = [s for s in (rest[(rest * E.DY // .5) == k] for k in np.unique(rest * E.DY // .5)) if len(s)]
        r[a] = np.concatenate([num[:, L[i]].ravel() for L in (walls, strips) if L for i in rng.integers(0, len(L), len(L))])
    return r
def learn(L, rows, seed=0):
    X, y = zip(*[(q[a][0].reshape(-1, q[a][0].shape[-1]), q[a][1].ravel()) for q in L for a in "xy"]); k = [r[a] for r in rows for a in "xy"] if rows else [slice(None)] * len(X); return E.fit(np.concatenate([x[i] for x, i in zip(X, k)]), np.concatenate([x[i] for x, i in zip(y, k)]), seed)
class Run:
    """Models kept per set of learning villas; own: the villa itself may be in it"""
    def __init__(s, D, rows=None, own=False): s.D, s.rows, s.own, s.m1, s.g1, s.m2 = D, rows, own, {}, {}, {}
    def r(s, tr): return [s.rows[u] for u in tr] if s.rows else None
    def one(s, tr, v):
        if tr not in s.m1: s.m1[tr] = learn([s.D[u][1] for u in tr], s.r(tr))
        if (tr, v) not in s.g1: s.g1[tr, v] = E.guess(s.m1[tr], s.D[v][1])
        return s.g1[tr, v]
    def two(s, tr, v):
        if tr not in s.m2: S = [E.second(s.D[u][1], s.one(tr if s.own else tuple(w for w in tr if w != u), u), s.D[u][0]) for u in tr]; s.m2[tr] = [learn(S, s.r(tr), k) for k in range(3)]
        q = E.second(s.D[v][1], s.one(tr, v), s.D[v][0]); g = [E.guess(m, q) for m in s.m2[tr]]; return {a: np.mean([h[a] for h in g], 0) for a in "xy"}
def table(P, D):
    """P: {key: (villa, chances)} -> per key and limit: shown, real, drawn, wrong, twice; and the walls"""
    S, M = {}, {}
    for key, (v, p) in P.items():
        H = D[v][0]; p = {a: np.where(np.array(H["zone"][a])[None], 0, p[a]).astype(np.float32) for a in "xy"}
        for t in LIM: w = W.solve(R.House(H["W"], H["DEPTH"]), p, t); S[key, t] = np.array([*map(float, Q.Y.score(w, H["T"])), C.twice(w)]); M[key, t] = w
    return S, M
bad = lambda s: s[3] / max(s[2] - s[4], 1e-9)
def pick(S, P, key, aim, own=False): u = [k for k in P if own or P[k][0] != P[key][0]]; return next((t for t in LIM if bad(sum(S[k, t] for k in u)) <= aim), LIM[-1])
J = {}
def report(name, P, D, own=False):
    S, M = table(P, D); o = {}
    for aim in (.05, .01):
        r = {k: S[k, pick(S, P, k, aim, own)] for k in P}; s = sum(r.values()); sh, wr = [q[0] / q[1] for q in r.values()], [bad(q) for q in r.values() if q[2] > 0]; o[aim] = (s[0] / s[1], bad(s)); J[f"{name} {aim}"] = {str(k): [P[k][0], pick(S, P, k, aim, own), *map(float, r[k]), M[k, pick(S, P, k, aim, own)]] for k in P}
        print(f"{name:34s} aim {aim}: all together shown {o[aim][0]:.3f}, wrong {o[aim][1]:.3f} ({s[3]:.1f} of {s[2] - s[4]:.0f} m) | single: shown middle {np.median(sh):.2f}, {min(sh):.2f} to {max(sh):.2f}; wrong " + (f"middle {np.median(wr):.2f}, {min(wr):.2f} to {max(wr):.2f}" if wr else "-") + f" ({len(P) - len(wr)} of {len(P)} drew nothing)", flush=True)
    if own: print("    every limit, shown/wrong: " + "  ".join(f"{t}: {sum(S[k, t] for k in P)[0] / sum(S[k, t] for k in P)[1]:.2f}/{bad(sum(S[k, t] for k in P)):.3f}" for t in LIM), flush=True)
    return o
def moved(D, rng):
    """Every wall at a wrong depth: labels and truth of a direction rolled together by 1.5 to 4 m"""
    N = {}
    for v, (H, q) in D.items():
        H, n = dict(H), {}; H["T"] = dict(H["T"])
        for a in "xy":
            full = q[a][1].shape[1] * E.DY; k = int(rng.uniform(1.5, 4.) / E.DY) * rng.choice([-1, 1]); n[a] = (q[a][0], np.roll(q[a][1], k, 1), *q[a][2:]); H["T"][a] = sorted([[(t + k * E.DY) % full, s] for t, s in H["T"][a]], key=lambda z: z[0])
        N[v] = (H, n)
    return N
al = tuple(NAMES4); others = lambda v: [u for u in NAMES4 if u != v]
if what == "ceiling":
    r = Run(D, own=True); print("LEARNED ON THE ANSWER, CEILING ONLY"); report("ceiling pass 1", {v: (v, r.one(al, v)) for v in NAMES4}, D, True); report("ceiling pass 2", {v: (v, r.two(al, v)) for v in NAMES4}, D, True)
    for k in range(3): N = moved(D, np.random.default_rng(70 + k)); r = Run(N, own=True); report(f"CONTROL {k}, walls moved, pass 2", {v: (v, r.two(al, v)) for v in NAMES4}, N, True)
elif what == "curve":
    r = Run(D)
    for n in (1, 2, 3):
        K = [(tr, v) for v in NAMES4 for tr in itertools.combinations(others(v), n)]; report(f"{n} villas, pass 1", {k: (k[1], r.one(*k)) for k in K}, D)
        if n > 1: report(f"{n} villas, pass 2", {k: (k[1], r.two(*k)) for k in K}, D)
else:
    A = []
    for k in range(int(sys.argv[4])): rng = np.random.default_rng(900 + k); r = Run(D, {v: draw(v, rng) for v in NAMES4}); A.append(report(f"draw {k}, pass 2", {v: (v, r.two(tuple(others(v)), v)) for v in NAMES4}, D)); json.dump(J, open(out, "w"), default=float)
    for aim in (.05, .01): q = np.array([a[aim] for a in A]); print(f"SCATTER aim {aim}, {len(q)} draws: shown mean {q[:, 0].mean():.3f}, sd {q[:, 0].std(ddof=1):.3f}, {q[:, 0].min():.3f} to {q[:, 0].max():.3f} | wrong mean {q[:, 1].mean():.3f}, sd {q[:, 1].std(ddof=1):.3f}, {q[:, 1].min():.3f} to {q[:, 1].max():.3f}")
json.dump(J, open(out, "w"), default=float); print(f"{time.time() - t0:.0f} s")
