"""Why does the frozen rule show nothing on G503 front from 20 m? Simulated, stored scans, rule untouched; the true plan is used here, so this explains and scores nothing.
Per true inner wall: metres of lanes, depth behind the face, inside a strip nobody can look at?, middle level at its depth (dB against the face), share of lanes over the -32 dB limit,
and its rank: share of the wall-free depths of the same lane that are quieter (0.5 = no echo of its own, near 1 = stands out).
  python sim/lab/claude_g503_why.py G502 west G502 front G503 front"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA=sys.argv[1], SIDE=sys.argv[2])
import numpy as np, crane_far_v3 as V3
T, R, S = V3.T, V3.R, V3.S
for h, side in zip(sys.argv[1::2], sys.argv[2::2]):
    f = next(p for p in (f"results/neon/raw_hollow_{h}_{side}_far20_pole{k}.npz" for k in ("_aim", "")) if os.path.exists(p))
    q, M = V3.face(f); u, v, A = q["u"], q["v"], np.where(np.isfinite(q["Az"]), q["Az"], -999.); P = R.places(q); dep = np.array([T.from_face(q, x) for x in v])
    ok = np.array([.8 < d < q["deep"] - .6 and not T.unseen_depth(q, d) for d in dep]); top = lambda k, z: A[k][np.abs(v - z - .15) <= .12].max(initial=-999.)          # -999 = off the map
    D = np.arange(v.min(), v.max() - .3, .2); D = np.array([z for z in D if .8 < T.from_face(q, z) < q["deep"] - .6 and not T.unseen_depth(q, T.from_face(q, z))])
    print(f"== {h} {side} ({os.path.basename(f)}): garden {q['gap']:.2f} m, house {q['deep']:.1f} m deep, drawn {len(M) * .1:.1f} m; -32 dB limit; {ok.mean():.0%} of depths can be looked at")
    tot = {}
    for w in sorted(q["W"], key=lambda w: (w["z"][0] > 3, T.from_face(q, w["at"]))):
        L = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0]]
        if not L: continue
        d = T.from_face(q, w["at"]); hid = T.unseen_depth(q, d); lev = np.array([top(k, w["at"]) for k in L]); rank = []
        for k, l in zip(L, lev):
            free = [top(k, z) for z in D if all(abs(z - p) > .5 for p in P[k])]
            if free: rank.append(np.mean(np.array(free) < l))
        name = "up" if w["z"][0] > 3 else "ground"; t = tot.setdefault((name, bool(hid)), [0, 0, []]); t[0] += len(L); t[1] += (lev > -32).sum(); t[2] += rank
        print(f"  {name:6s} {w['name']:14s} {len(L) * .1:4.1f} m at {d:5.2f} m {'STRIP' if hid else '     '} level {np.median(lev):6.1f} dB, over limit {np.mean(lev > -32):4.0%}, rank {np.mean(rank) if rank else float('nan'):.2f}")
    for (name, hid), t in tot.items(): print(f"  sum {name}{' in a strip' if hid else ''}: {t[0] * .1:.1f} m, over limit {t[1] / t[0]:.0%}, rank {np.mean(t[2]) if t[2] else float('nan'):.2f}")
    wr = [round(float(T.from_face(q, p)), 1) for k, p in M if not any(abs(z - p) <= .3 for z in P[k])]
    print("  wrong lines, metres by depth:", {float(b): round(wr.count(b) * .1, 1) for b in sorted(set(wr))})
