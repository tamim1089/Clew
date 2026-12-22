"""Left-out table for the learned rule with the whole-floor step (simulated). The chance limit of every group is chosen on the other groups only, so the result is not flattered by the choice.
Usage: python lines4_table2.py <folder with group<n>.npz> <cache folder> <out json> [pass 1 or 2]"""
import sys, json, glob, os, numpy as np, lines4_learn as L, lines4_plan as W, lines4_close as C, lines4 as Q
o, cache, out = sys.argv[1:4]; n = (sys.argv[4:] or ["2"])[0]; G, P = [], {}; T = (.5, .7, .8, .9, .94, .96, .97, .98, .985, .99, .993, .996)
for f in sorted(glob.glob(o + "/group*.npz"), key=lambda f: int(os.path.basename(f)[5:-4])):
    with np.load(f) as z: G.append(sorted({k.split("_")[0] for k in z.files}, key=lambda v: int(v[1:]))); P.update({v: {a: z[f"{v}_{a}_{n}"] for a in "xy"} for v in G[-1]})
V = {v: L.Villa(v, cache) for v in P}; R = {(v, t): W.solve(V[v], P[v], t) for v in P for t in T}; S = {k: np.array([*map(float, Q.Y.score(r, V[k[0]].T)), C.twice(r)]) for k, r in R.items()}
tot = lambda L_, t: sum(S[v, t] for v in L_); bad = lambda s: s[3] / max(s[2] - s[4], 1e-9)
print(len(P), "villas,", len(G), "groups, pass", n)
for t in T: s = tot(P, t); print(f"  limit {t}: shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({bad(s):.4f}), twice {s[4]:.1f}")
J = {}
for lim in (.01, .02, .05):
    pick = {}
    for g in G: ok = [t for t in T if bad(tot([v for v in P if v not in g], t)) <= lim]; pick.update({v: min(ok) if ok else T[-1] for v in g})
    s = sum(S[v, pick[v]] for v in P); print(f"LEFT OUT, aim {lim}: shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({bad(s):.4f}), twice {s[4]:.1f}, limits {sorted(set(pick.values()))} |", C.text([C.parts(R[v, pick[v]], V[v].T, V[v].W, V[v].DEPTH) for v in P]))
    J[lim] = {v: [pick[v], *map(float, S[v, pick[v]])] for v in P}
print("per villa, aim 0.01 [shown, wrong m]:", "; ".join(f"{v} {q[1] / q[2]:.2f}, {q[4]:.1f}" for v, q in J[.01].items())); json.dump(J, open(out, "w"))
