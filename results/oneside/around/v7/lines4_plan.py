"""The whole floor at once (simulated): from the chances of lines4_learn.py to the set of 0.5 m wall pieces with the best total. Each piece brings log odds less a price; each wall end that rests on no crossing wall costs FREE, one that does costs REST; two lines within GAP m are the same wall. Solved exactly (integer program).
Usage: python lines4_plan.py <chances.npz> <cache folder> <pass 1 or 2> [free rest]"""
import sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np, lines4_learn as L, lines4 as Q
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix
from scipy.ndimage import maximum_filter1d as mf, uniform_filter1d
PC = L.ST * Q.DX


def solve(V, P, thr, free=3., rest=.5, gap=.6, least=.03):
    """{axis: [[at, from, to, weight], ...]}. thr: chance a piece needs to pay for itself."""
    lo = lambda p: np.log(p / (1 - p)); price = lo(thr); LN = []                                                                      # candidate lines (axis, column, log odds per piece)
    for a in "xy":
        m = mf(P[a], 5, axis=1); s = np.maximum(lo(m.clip(1e-3, .999)) - lo(least), 0).sum(0); s = s + np.where(s > 0, uniform_filter1d(P[a].sum(0), 7), 0); c = 0
        while s.max() > 1 and c < 45: j = int(s.argmax()); LN.append((a, j, lo(m[:, j].clip(1e-3, .999)))); s[max(j - 4, 0):j + 5] = 0; c += 1
    if not LN: return dict(x=[], y=[])
    def middle(a, j, i=slice(None)): c0 = P[a][i, max(j - 3, 0):j + 4].sum(0); return (max(j - 3, 0) + float((c0 * np.arange(len(c0))).sum() / max(c0.sum(), 1e-9)) + .5) * Q.DY
    at = [(j + .5) * Q.DY for _, j, _ in LN]; idx = {}; per = [np.array([middle(a, j, slice(i, i + 1)) for i in range(len(w))]) for a, j, w in LN]
    for k, (_, _, w) in enumerate(LN):
        for i in range(len(w)): idx[k, i] = len(idx)
    N = len(idx); cost = np.zeros(N); r, c, d, ub, ext = [], [], [], [], []
    def add(t, u):
        for q, v in t: r.append(len(ub)); c.append(q); d.append(v)
        ub.append(u)
    for k, (a, _, w) in enumerate(LN):
        for i, v in enumerate(w): cost[idx[k, i]] = -(v - price)
        for i in range(1, len(w)):                                                                                                     # an end between piece i-1 and i; the outer walls are always there
            u = i * PC; near = {idx[q, int(p.clip(0, len(z) * PC - .01) // PC)] for q, (b, _, z) in enumerate(LN) if b != a and abs(at[q] - u) <= .45 for p in (np.float64(at[k] - .3), np.float64(at[k] + .3))}
            for me, no in ((i, i - 1), (i - 1, i)):
                e = N + len(ext); ext += [rest, free - rest]; add([(idx[k, me], 1), (idx[k, no], -1), (e, -1)], 0); add([(idx[k, me], 1), (idx[k, no], -1), (e + 1, -1), *[(q, -1) for q in near]], 0)
        for q in range(k):
            if LN[q][0] == a and abs(at[q] - at[k]) < 1.0:                                                                            # within gap m always one wall, up to 0.7 m unless the chance dips in between
                mm = np.abs(per[q] - per[k]); ok = (mm >= gap) & (L.dip(P[a], LN[q][1], LN[k][1]) | (mm >= .75))      # measured between the places where the lines are drawn, piece by piece
                for i in np.flatnonzero(~ok): add([(idx[k, i], 1), (idx[q, i], 1)], 1)
    A = coo_matrix((d, (r, c)), shape=(len(ub), N + len(ext))); x = milp(np.r_[cost, ext], constraints=LinearConstraint(A, -np.inf, ub), integrality=np.r_[np.ones(N), np.zeros(len(ext))], bounds=Bounds(0, 1), options=dict(time_limit=30, mip_rel_gap=1e-3)); R = dict(x=[], y=[])
    if x.x is None: raise RuntimeError(f"{V.v}: no answer from the solver: {x.message}")
    for k, (a, j, w) in enumerate(LN):
        on = np.array([x.x[idx[k, i]] > .5 for i in range(len(w))]); g = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); W = V.size(L.SIDES[a][0])[0]
        for s, e in zip(g[::2], g[1::2]): R[a].append([middle(a, j, slice(s, e)), s * PC, min(e * PC, W), int((e - s) * 10)])
    return R


def one(a): v, cache, P, t, f, r = a; V = L.Villa(v, cache); return v, t, [float(q) for q in Q.Y.score(solve(V, P, t, f, r), V.T)]


if __name__ == "__main__":
    z = np.load(sys.argv[1]); cache, p = sys.argv[2:4]; f, r = (float(q) for q in (sys.argv[4:6] or (3, .5))); names = sorted({k.split("_")[0] for k in z.files}, key=lambda v: int(v[1:])); T = (.3, .5, .7, .8, .9, .95, .97, .985, .993); B = {}
    with ProcessPoolExecutor(2) as ex:
        for v, t, s in ex.map(one, [(v, cache, {a: z[f"{v}_{a}_{p}"] for a in "xy"}, t, f, r) for t in T for v in names]): B.setdefault(t, {})[v] = s
    for t in T: a = np.array(list(B[t].values())); print(f"whole floor, pass {p}, free {f} rest {r}, piece chance {t}: shown {a[:, 0].sum() / a[:, 1].sum():.3f}  wrong {a[:, 3].sum():.1f} of {a[:, 2].sum():.0f} m ({a[:, 3].sum() / max(a[:, 2].sum(), 1e-9):.4f})  worst {max(B[t], key=lambda v: B[t][v][3])} {a[:, 3].max():.1f} m", flush=True)
    json.dump({str(t): b for t, b in B.items()}, open(sys.argv[1][:-4] + f"_plan{p}_{f}_{r}.json", "w"))
