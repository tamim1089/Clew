"""Crow round 3: one pass over the four front street scans at home, six rows. Simulated, truth only scores."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as V4
V, T = V4.V, V4.T; S, R = T.S, T.R; both = ("ground", "up"); H = ("G501", "G502", "G504", "G505")
def auc(p, n):
    n = np.sort(n); return float(((np.searchsorted(n, p, "left") + np.searchsorted(n, p, "right")) / 2).mean() / len(n))
train = []
for i in range(509, 541):
    try: train.append(S.walls_of(f"G{i}", "front") + S.walls_of(f"G{i}", "front", True))
    except Exception as e: pass
print("habit houses", len(train))
C_, B_ = [], []
for h in H:
    q, M = V.face(f"results/neon/raw_hollow_{h}_front_far20_pole_back10.npz")
    Mb = [(k, p) for k, p in R.lines(q, "B") if not T.unseen_depth(q, T.from_face(q, p))] if q["heard"] else []
    c, b = V.score(q, M, both), V.score(q, Mb, both); C_.append(c[0] / c[1]); B_.append(b[0] / b[1])
    every = R.places(q); inside = sum(T.unseen_depth(q, T.from_face(q, z)) for m in every for z in m); n = sum(map(len, every))
    got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    walls = []
    for w in q["W"]:
        at = [k for k, x in enumerate(q["u"]) if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0] and not T.unseen_depth(q, T.from_face(q, w["at"]))]
        if len(at) >= 5: walls.append(np.mean([any(abs(w["at"] - p) <= .2 for p in got.get(k, [])) for k in at]) >= .5)
    u, v, A = q["u"], q["v"], q["Az"]; d = np.array([T.from_face(q, x) for x in v]); ok = np.array([not T.unseen_depth(q, x) for x in d])
    last = max(T.from_face(q, w["at"]) for w in q["W"]); step = max(1, int(round(.1 / abs(v[1] - v[0]))))
    J = [j for j in range(0, len(v), step) if ok[j] and 1.2 <= d[j] <= last]; lab = []; e = []; pr = []
    for k, x in enumerate(u):
        ats = [np.array([w["at"] for w in W if w["a"] < x < w["b"]]) for W in train]
        for j in J:
            gap = min((abs(z - v[j]) for z in every[k]), default=9)
            if .1 < gap <= .3: continue
            lab.append(gap <= .1); e.append(A[k][np.abs(v - v[j]) <= .1].max()); pr.append(np.mean([len(a) > 0 and np.abs(a - v[j]).min() <= .15 for a in ats]))
    lab, e, pr = np.array(lab), np.array(e), np.array(pr); both_ = e + 10 * np.log10(pr + .01)
    a1, a2, a3 = (auc(s[lab], s[~lab]) for s in (e, both_, pr))
    print(f"{h}: rule shown {C_[-1]:.2f}, with own garden depth {B_[-1]:.2f} | P9.8.2 own depth {q['g']:.2f} m, tape {q['gap']:.2f} m | P9.10.24 wall places in copy strips {inside}/{n} = {inside / n:.2f} | P10.2.12 walls half shown {sum(walls)}/{len(walls)}, places {C_[-1]:.2f} | P9.10.11 AUC echo {a1:.2f}, echo+habit {a2:.2f}, habit {a3:.2f}")
g = np.random.default_rng(1); m = [np.mean(g.choice(C_, len(C_))) for _ in range(10000)]
print(f"P10.4.4 shown per house {[round(float(x), 2) for x in C_]}, mean {np.mean(C_):.2f}, 95 % {np.percentile(m, 2.5):.2f} to {np.percentile(m, 97.5):.2f}")
print(f"P10.4.6 tape minus own depth per house {[round(float(a - b), 2) for a, b in zip(C_, B_)]}")
