"""Where is a doorway lost? Check of claude_shut_leaf.py's count on one basis, then the echo map at doorways and wall ends of G501 and G502. Simulated, seen houses, a look; no rule changes.
  python sim/lab/crane_door.py"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
R, V = O.R, O.V
def other_wall(q, w, u): return any(o is not w and abs(o["at"] - w["at"]) <= .5 and o["a"] < u < o["b"] and not any(c <= u <= e for c, e in o["doors"]) for o in q["W"])
T = {t: np.zeros((4,)) for t in ("wall", "shut", "open")}; steps = []; edge = {}; over = {t: [0, 0] for t in T}
for h in ("G501", "G502", "G503", "G504", "G505"):
    for s in ("front", "back"):
        if not os.path.exists(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"): continue
        q = O.load(h, s); M = O.lines(q); import villa; u, v, A = q["u"], q["v"], q["Az"]
        L = {}
        for f in villa.FURNITURE:
            if f["name"].startswith("door_"): L.setdefault("_".join(f["name"].split("_")[1:-1]), []).append(f["box"])
        for w in q["W"]:
            if V.unseen_depth(q, V.from_face(q, w["at"])): continue
            j = (v >= w["at"] - .05) & (v <= w["at"] + .35) if not q["flip"] else (v <= w["at"] + .05) & (v >= w["at"] - .35)
            lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not other_wall(q, w, x)]
            def kind(k):
                for a, b in w["doors"]:
                    if a <= u[k] <= b: return "shut" if any(l[0] < (a + b) / 2 < l[1] for l in L.get(w["name"], [])) else "open"
                return "wall"
            for k in lanes:
                t = kind(k)
                for i, tol in enumerate((.3, .2)):
                    T[t][2 * i] += any(kk == k and abs(p - w["at"]) <= tol for kk, p in M); T[t][2 * i + 1] += 1
            if h not in ("G501", "G502") or not j.any() or not q["heard"]: continue
            lev = {k: A[k, j].max() for k in range(len(u)) if A[k, j].max() > -900}
            for a, b in w["doors"]:
                door = [lev[k] for k in lanes if a <= u[k] <= b and k in lev]; beside = [lev[k] for k in lanes if kind(k) == "wall" and (a - 1 <= u[k] < a or b < u[k] <= b + 1) and k in lev]
                if len(door) >= 3 and len(beside) >= 3:
                    t = kind(next(k for k in lanes if a <= u[k] <= b)); ref = np.median(beside)
                    steps.append((h, s, w["name"], round(a, 1), t, round(float(ref - np.median(door)), 1), float(np.mean(np.array(door) > q["lim"])), float(np.mean(np.array(beside) > q["lim"]))))
                    for jamb, sign in ((a, 1), (b, -1)):
                        for k in lanes:
                            d = sign * (u[k] - jamb)
                            if -.75 <= d <= .45 and k in lev: edge.setdefault(round(float(np.floor(d / .15) * .15), 2), []).append(lev[k] - ref)
for t, a in T.items(): print(f"count, same places, strips and files for all three: {t:4s} {a[1] * .1:5.1f} m | drawn within 0.3 m {a[0] / a[1]:.2f}, within 0.2 m {a[2] / a[3]:.2f}")
for x in steps: print(f"doorway {x[0]} {x[1]:5s} {x[2]:13s} at x {x[3]:5.1f} {x[4]:4s}: wall beside minus doorway {x[5]:+5.1f} dB; lanes over the limit: doorway {x[6]:.2f}, beside {x[7]:.2f}")
for t in ("shut", "open"):
    d = [x[5] for x in steps if x[4] == t]
    if d: print(f"{t}: {len(d)} doorway views, median {np.median(d):+.1f} dB, range {min(d):+.1f} to {max(d):+.1f}, {sum(z >= 6 for z in d)} of {len(d)} at 6 dB or more")
print("level against the wall beside, by distance from the jamb (m, + is into the doorway):", " ".join(f"{k:+.2f}:{np.median(e):+.1f}" for k, e in sorted(edge.items())))
x = np.arange(-2, 2, .01); step = (x < 0).astype(float); box = np.convolve(step, np.ones(50) / 50, "same")          # the map's own blur: 0.5 m coherent box, then a 0.7 m running median in dB
db = 20 * np.log10(box + 1e-3); med = np.array([np.median(db[max(0, i - 35):i + 36]) for i in range(len(x))])
for n in (-3, -6, -10): print(f"map's own blur on a perfect wall end: {n} dB reached {x[(x > -1) & (med < n)][0]:+.2f} m past the true end")
ends = {}; n = 0
for h in ("G501", "G502"):
    for s in ("front", "back"):
        q = O.load(h, s); u, v, A = q["u"], q["v"], q["Az"]
        if not q["heard"]: continue
        for w in q["W"]:
            if V.unseen_depth(q, V.from_face(q, w["at"])): continue
            j = (v >= w["at"] - .05) & (v <= w["at"] + .35)
            for end, sign in ((w["a"], -1), (w["b"], 1)):
                if any(o is not w and abs(o["at"] - w["at"]) <= .5 and o["a"] < end + sign * 1. and o["b"] > end + sign * .1 for o in q["W"]): continue
                inside = [A[k, j].max() for k in range(len(u)) if .3 < -sign * (u[k] - end) <= 1.3 and A[k, j].max() > -900]
                out_ = [(sign * (u[k] - end), A[k, j].max()) for k in range(len(u)) if -.3 <= sign * (u[k] - end) <= 1.5 and A[k, j].max() > -900]
                if len(inside) < 5 or not any(d > .6 for d, _ in out_) or np.median(inside) <= q["lim"]: continue
                n += 1
                for d, l in out_: ends.setdefault(round(float(np.floor(d / .2) * .2), 1), []).append(l - np.median(inside))
print(f"true wall ends with open space beyond and a loud wall ({n} views), level against the wall by distance past the end:", " ".join(f"{k:+.1f}:{np.median(e):+.1f}" for k, e in sorted(ends.items())))
