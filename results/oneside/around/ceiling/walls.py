"""Step 1, ground floor walls (simulated): for each metre of real inner wall, was it drawn by version 3 with tidy, and if not, do the soft maps hold an echo there?
Echo there = evidence of the metre above the 95 % point of the evidence at places in the same villa and side with no wall within 0.5 m. Usage: walls.py <villa> ..."""
import sys, os, json; sys.path[:0] = ["results/oneside/around/reality"]; A = sys.argv[1:]; sys.argv = ["x", "0"]
import numpy as np, fullness as W, lines4 as Q
Q.SOFT = "data/err/soft0"; DX, DY = Q.DX, Q.DY; OUT = []
for v in A:
    try: V = Q.Villa(v)
    except Exception as x: print(v, "no cache", repr(x)[:80]); continue
    R = Q.Y.tidy({a: Q.Y.runs(V.D3[a]) for a in "xy"}, V.W, V.DEPTH)[0]; Es, per = Q.evidence(V, W.tab, dict(W.o, front=1)); n = int(round(1 / DX)); null = {}
    for s in Es:                                                                   # evidence of 1 m pieces at depths with no wall within 0.5 m
        ax = "x" if s in ("front", "back") else "y"; E = Es[s][0]; D = [V.across(s, w[0]) for w in V.T[ax]]; js = [j for j in range(int(.8 / DY), E.shape[1] - 14) if all(abs((j + .5) * DY - d) > .5 for d in D)]
        null[s] = np.array([[E[i:i + n, j - 2:j + 3].sum(0).max() for i in range(0, E.shape[0] - n + 1, n)] for j in js[::3]]).ravel()
    for ax in "xy":
        for at, spans in V.T[ax]:
            a, b = spans[0][0], spans[-1][1]
            for p in np.arange(a, b - .5, 1.):
                q = min(p + 1, b); z = Q.Y.score(R, {"x": [], "y": [], ax: [[at, [[p, q]]]]}); shown = float(z[0]) / max(float(z[1]), .01) >= .5; best = (-1, None, 1., 0.)
                for s in dict(x=("front", "back"), y=("west", "east"))[ax]:
                    if s not in Es: continue
                    own = float(V.across(s, at)); j = int(own / DY); i = int(p / DX); E = Es[s][0]
                    if not 2 < j < E.shape[1] - 3 or i + 2 > E.shape[0]: continue
                    e = float(E[i:i + n, j - 2:j + 3].sum(0).max()); pc = float((null[s] < e).mean()); dull = float(np.mean([(g[i:i + n, j - 2:j + 3] == 0).all() for g in per[s].values()]))
                    if pc > best[0]: best = (pc, s, dull, own)
                OUT.append(dict(v=v, ax=ax, at=at, p=round(float(p), 2), m=round(float(q - p), 2), shown=bool(shown), pc=round(best[0], 3), side=best[1], dull=round(best[2], 2), own=round(best[3], 2)))
json.dump(OUT, open(f"results/oneside/around/ceiling/walls_{A[0]}_{A[-1]}.json", "w"))
S = lambda f: sum(o["m"] for o in OUT if f(o)); t = S(lambda o: 1); miss = lambda o: not o["shown"]
print(f"{A[0]} to {A[-1]}: {t:.0f} m real, drawn {S(lambda o: o['shown']) / t:.3f} | missed, echo there {S(lambda o: miss(o) and o['pc'] >= .95) / t:.3f} | missed, blind depth {S(lambda o: miss(o) and o['pc'] < .95 and o['dull'] >= .5) / t:.3f} | missed, no echo in the maps {S(lambda o: miss(o) and o['pc'] < .95 and o['dull'] < .5) / t:.3f}")
for v in A:
    x = [o for o in OUT if o["v"] == v]; w = sum(o["m"] for o in x) or 1; print(v, f"{w:.0f} m, drawn {sum(o['m'] for o in x if o['shown']) / w:.2f}, echo there {sum(o['m'] for o in x if miss(o) and o['pc'] >= .95) / w:.2f}, blind {sum(o['m'] for o in x if miss(o) and o['pc'] < .95 and o['dull'] >= .5) / w:.2f}, no echo {sum(o['m'] for o in x if miss(o) and o['pc'] < .95 and o['dull'] < .5) / w:.2f}")
