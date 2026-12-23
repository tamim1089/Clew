"""Crow: is the wall information in the far front scans at all? No threshold, no rule. Simulated; truth only scores.
AUC = chance that the map level at a true wall place (best within 0.1 m) is above that at a wall-free place (same window, no wall of either floor within 0.3 m).
Depths 1.2 m behind the face to the last wall, garden-depth strips left out. Control: the same with every wall moved 1.0 m. argv: G501 G502 G504"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_two as T
S, R = T.S, T.R
def auc(p, n):
    n = np.sort(n); return float(((np.searchsorted(n, p, "left") + np.searchsorted(n, p, "right")) / 2).mean() / len(n))
for h in sys.argv[1:]:
    q = R.load(f"results/neon/raw_hollow_{h}_front_far20_pole_back10.npz")
    A, u, v = q["Az"], q["u"], q["v"]; assert A.shape == (len(u), len(v))
    d = np.array([T.from_face(q, x) for x in v]); ok = np.array([not T.unseen_depth(q, x) for x in d])
    last = max(T.from_face(q, w["at"]) for w in q["W"])
    for fl, up in (("ground", False), ("upstairs", True)):
        out = []
        for shift in (0., 1.):
            every = R.places(q, shift); mine = R.places(dict(q, W=[w for w in q["W"] if (w["z"][0] > 3) == up]), shift); pos, neg = [], []
            for k in range(len(u)):
                win = lambda z: np.abs(v - z) <= .1
                pos += [A[k][win(z)].max() for z in mine[k] if 1.2 <= T.from_face(q, z) <= last + 1 and not T.unseen_depth(q, T.from_face(q, z - shift)) and win(z).any()]
                for j in range(0, len(v), max(1, int(round(.1 / abs(v[1] - v[0]))))):
                    if ok[j] and 1.2 <= d[j] <= last and all(abs(z - v[j]) > .3 for z in every[k]): neg.append(A[k][win(v[j])].max())
            out.append((auc(np.array(pos), np.array(neg)), len(pos), len(neg)))
        print(f"{h} {fl}: AUC {out[0][0]:.2f} ({out[0][1]} wall places, {out[0][2]} free) | walls moved 1 m {out[1][0]:.2f}", flush=True)
