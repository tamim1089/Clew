"""Attack on claude_g503_why.py. Simulated, stored scans, frozen rule files untouched (strip width is changed in memory only). True plan explains and scores nothing.
  python sim/lab/otter_g503_break.py rank|strip|back"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G503" if sys.argv[1] == "back" else "G502", SIDE="front")
import numpy as np, crane_far_v3 as V3
T, R, S = V3.T, V3.R, V3.S
def load(h, side, k):
    q, M = V3.face(f"results/neon/raw_hollow_{h}_{side}_far20_pole{k}.npz"); return q, M
if sys.argv[1] == "rank":
    for h, side, k in (("G502", "front", "_aim"), ("G502", "front", ""), ("G502", "west", "_aim"), ("G502", "west", ""), ("G503", "front", "")):
        q, M = load(h, side, k); u, v, A = q["u"], q["v"], np.where(np.isfinite(q["Az"]), q["Az"], -999.); P = R.places(q); dep = np.array([T.from_face(q, x) for x in v])
        d_ = np.load(f"results/neon/raw_hollow_{h}_{side}_far20_pole{k}.npz"); flags = {x: str(d_[x]) for x in ("aim", "union") if x in d_.files}
        print(f"== {h} {side}{k} {flags}")
        for w in q["W"]:
            L = [i for i, x in enumerate(u) if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0]]
            if not L: continue
            d = T.from_face(q, w["at"]); out = []
            for win, half in ((.12, 99.), (.12, 1.5), (.3, 1.5)):          # rank against all free depths, then only free depths within 1.5 m
                top = lambda i, z: A[i][np.abs(v - z - .15) <= win].max(initial=-999.)
                D = [z for z in np.arange(v.min(), v.max() - .3, .2) if .8 < T.from_face(q, z) < q["deep"] - .6 and not T.unseen_depth(q, T.from_face(q, z)) and abs(T.from_face(q, z) - d) <= half]
                rank, con = [], []
                for i in L:
                    free = [top(i, z) for z in D if all(abs(z - p) > .5 for p in P[i])]
                    if free: rank.append(np.mean(np.array(free) < top(i, w["at"]))); con.append(top(i, w["at"]) - np.median(free))
                out.append(f"{np.mean(rank):.2f} {np.median(con):+.0f} dB" if rank else "n/a")
            lev = np.array([A[i][np.abs(v - w["at"] - .15) <= .12].max(initial=-999.) for i in L])
            print(f"  {w['name']:13s} {len(L) * .1:4.1f} m at {d:5.2f} m: level {np.median(lev):6.1f} | rank/contrast all depths {out[0]} | near {out[1]} | near, wide window {out[2]}")
if sys.argv[1] == "strip":
    for width in (.25, .125, 0.):
        T.STRIP = width; S.B_GHOST = width if width else -1.
        for h, side, k in (("G503", "front", ""), ("G502", "front", "_aim"), ("G502", "west", "_aim")):
            q, M = load(h, side, k); P = R.places(q); got = {}
            for i, p in M: got.setdefault(i, []).append(p)
            hit = sum(any(abs(z - p) <= .2 for p in got.get(i, [])) for i, m in enumerate(P) for z in m)
            wrong = [(i, p) for i, p in M if not any(abs(z - p) <= .3 for z in P[i])]
            gar = sum(min(abs(T.from_face(q, p) - q["gap"]), abs(T.from_face(q, p) - 2 * q["gap"])) <= .25 for i, p in wrong)
            near = sum(min(abs(T.from_face(q, p) + .15 - q["gap"]), abs(T.from_face(q, p) + .15 - 2 * q["gap"])) <= .3 for i, p in wrong)
            h1 = [round(float(T.from_face(q, p)), 2) for i, p in M if abs(p - 4.99) <= .2] if h == "G503" else []
            if h1: print(f"   G503 lines on the hall wall: {len(h1) * .1:.1f} m at depths {sorted(set(h1))}")
            names = {}
            for w in q["W"]:
                n = sum(any(abs(p - w["at"]) <= .2 for p in got.get(i, [])) for i, x in enumerate(q["u"]) if w["a"] < x < w["b"])
                if n: names[w["name"]] = round(n * .1, 1)
            print(f"strip ±{width:.3f} {h} {side}: shown {hit / sum(map(len, P)):.2f} of {sum(map(len, P)) * .1:.1f} m, wrong {len(wrong) * .1:.1f} of {len(M) * .1:.1f} m drawn, wrong within 0.3 m of the garden echo itself {near * .1:.1f} m | {names}", flush=True)
if sys.argv[1] == "back":
    q, M = load("G503", "front", "")
    for w in q["W"]: print(f"  {w['name']:13s} at {w['at']:.2f} from front, x {w['a']:.1f} to {w['b']:.1f}, z {w['z'][0]:.1f}, doors {[(round(float(a), 1), round(float(b), 1)) for a, b in w['doors']]}")
if sys.argv[1] == "ceil":
    q, M = load("G503", "front", ""); u, v, raw = q["u"], q["v"], q["Az"]; A = np.where(np.isfinite(raw), raw, -999.); P = R.places(q)
    D = [z for z in np.arange(v.min(), v.max() - .3, .2) if .8 < T.from_face(q, z) < q["deep"] - .6 and not T.unseen_depth(q, T.from_face(q, z))]
    tot = 0; got = {.9: 0, .75: 0}
    for w in q["W"]:
        L = [i for i, x in enumerate(u) if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0]]; tot += len(L); r = []; nan = []
        for i in L:
            top = lambda z: A[i][np.abs(v - z - .15) <= .12].max(initial=-999.)
            free = np.array([top(z) for z in D if all(abs(z - p) > .5 for p in P[i])]); r.append(np.mean(free < top(w["at"])))
            nan.append(not np.isfinite(raw[i][np.abs(v - w["at"] - .15) <= .12]).any())
        r = np.array(r)
        for t in got: got[t] += (r >= t).sum()
        print(f"  {w['name']:13s} {len(L) * .1:4.1f} m: lanes above 90 % of its own wall-free depths {np.mean(r >= .9):4.0%}, above 75 % {np.mean(r >= .75):4.0%}, no data {np.mean(nan):4.0%}")
    for t, n in got.items(): print(f"all walls: {n * .1:.1f} of {tot * .1:.1f} m stand above {t:.0%} of wall-free depths = {n / tot:.0%}")
