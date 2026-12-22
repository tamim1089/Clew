# COPY for houses of any width, written by sim/wide/build.py from sim/lab/lines4_stand.py, md5 74325fb02b435013024688e7525c06ba. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Do true walls stand out from empty floor in a set of soft maps? No wall rule, nothing fitted. Simulated.
Usage: HARD=1 VILLA=G501 PYTHONPATH=sim:sim/lab python lines4_stand.py <name>=<soft folder>:<kinds, e.g. west+east+back+boom> ...
Reads spray_<villa>_h_<kind>_cf0.3_rep.bin. The same places are compared in every set. A villa from G400 to G440 is refused.
Two scores: (1) a true 0.5 m piece against empty places at the same depth and side (0.5 = coin toss); (2) whole walls: a wall seen from one side stands out when its mean share of heights with a mark is above that of at least 95 % of the empty lines over the same steps within 1.5 m of depth.
Order of a wall: 1 = nothing in front at that step, 2 = one inner wall in front, 3 = two or more."""
import os, sys, json, numpy as np
DX, DY, FAR, SHIFT = .5, .05, 30.0, .087; OF = dict(west="west", east="east", back="back", boom="front", front="front")


def share(f, w, dep):
    d = np.fromfile(f, np.float32).reshape(-1, 5); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .2) & (d[:, 1] < dep)]; hs = np.unique(np.round(d[:, 2], 2)); hs = hs[hs > 1.9]; d = d[np.round(d[:, 2], 2) > 1.9]
    nx, ny = int(w / DX), int(min(dep, FAR) / DY); A = np.zeros((len(hs), nx, ny + 2), bool); A[np.searchsorted(hs, np.round(d[:, 2], 2)), (d[:, 0] / DX).astype(int).clip(0, nx - 1), np.floor(d[:, 1] / DY).astype(int).clip(0, ny + 1)] = True
    return np.array([A[:, :, max(q - 2, 0):min(q + 3, ny)].any(2).mean(0) for q in range(ny)]).T                      # (step, depth): share of heights with a mark in 0.25 m


def truth(side, T, W, D, nx, ny):
    """(step, depth): 1 true, 0 empty, -1 too near to say; order; and per wall its columns."""
    ac = dict(west=lambda t: t, east=lambda t: W - t, front=lambda t: t, back=lambda t: D - t)[side]; w = sorted((ac(t), s) for t, s in T["x" if side in ("front", "back") else "y"]); y = (np.arange(ny) + .5) * DY; L = np.zeros((nx, ny), int); O = np.zeros((nx, ny), int); cols = [(e, {}) for e, _ in w]
    for i in range(nx):
        p = (i + .5) * DX; n = 0
        for k, (e, s) in enumerate(w):
            if not any(a <= p <= b for a, b in s): continue
            n += 1; a = np.abs(y - e - SHIFT * (n - 1)); L[i, a <= .35] = -1; cols[k][1][i] = (int(a.argmin()) if a.min() < .1 else -1, min(n, 3))
        for k in range(len(w)):
            if i in cols[k][1] and cols[k][1][i][0] >= 0: j, o = cols[k][1][i]; q = slice(max(j - 1, 0), j + 2); L[i, q] = 1; O[i, q] = o
    L[:, y < .7] = -1; return L, O, cols


def test(name, sides, T, W, D):
    P = []; walls = []
    for s, M in sides.items():
        nx, ny = M.shape; L, O, cols = truth(s, T, W, D, nx, ny); y = (np.arange(ny) + .5) * DY
        for i, j in np.argwhere(L == 1):
            b = np.abs(y - y[j]) <= .25; e = M[:, b][L[:, b] == 0]
            if len(e) > 5: P.append((O[i, j], (e < M[i, j]).mean() + .5 * (e == M[i, j]).mean(), M[i, j]))
        for e, c in cols:
            for o in (1, 2, 3):
                st = [i for i, (j, q) in c.items() if q == o and j >= 0]
                if len(st) < 2: continue
                v = np.mean([M[i, max(c[i][0] - 1, 0):c[i][0] + 2].max() for i in st]); j0 = int(np.median([c[i][0] for i in st])); E = [np.mean([M[i, max(j - 1, 0):j + 2].max() for i in st]) for j in range(max(j0 - 30, 14), min(j0 + 31, ny)) if (L[st, j] == 0).all()]
                if len(E) >= 8: walls.append((s, round(e, 2), o, len(st) * DX, v, np.mean(np.array(E) < v), np.median(E)))
    P = np.array(P); print(f"\n{name}"); R = {}
    for o, n in ((1, "nothing in front"), (2, "one wall in front"), (3, "two or more in front")):
        p, w = P[P[:, 0] == o], [q for q in walls if q[2] == o]; R[o] = (p[:, 1].mean() if len(p) else np.nan, sum(q[5] >= .95 for q in w), len(w)); print(f"  {n}: a true place beats an empty one {R[o][0]:.2f} ({len(p)} places); walls that stand out {R[o][1]} of {R[o][2]}, by length {sum(q[3] for q in w if q[5] >= .95):.1f} of {sum(q[3] for q in w):.1f} m")
    for q in walls: print("    %-5s %5.2f m, order %d, %4.1f m long: marks %.2f, empty lines near it %.2f, above %.2f of them" % (q[0], q[1], q[2], q[3], q[4], q[6], q[5]), "<- stands out" if q[5] >= .95 else "")
    return R


def main():
    v = os.environ["VILLA"]; assert not 400 <= int(v[1:]) <= 440, "final test villa, not to be opened"
    import lines as Lz; P, A = Lz.P, Lz.A; T = {a: [[float(t), [[float(p), float(q)] for p, q in s]] for _, t, s in P.truth(a)] for a in "xy"}; W, D = float(A.W), float(A.DEPTH); J = {}
    for w in sys.argv[1:]:
        n, r = w.split("="); f, k = r.rsplit(":", 1); J[n] = test(n, {OF[q]: share(f"{f}/spray_{v}_h_{q}_cf0.3_rep.bin", *((W, D) if OF[q] in ("back", "front") else (D, W))) for q in k.split("+")}, T, W, D)


if __name__ == "__main__": main()
