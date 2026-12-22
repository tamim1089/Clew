"""Why are left-to-right walls of G504 missed by Claude's frozen wall rule? Per wall, per place along the walk. Cached front and back maps. Truth used only to explain. Simulated. No new filter. Run: ... crane_hall.py [G504]"""
import sys, os, importlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_wall_rule as R, claude_wall_rule_fb as FB, crane_controls as C
from scipy.ndimage import maximum_filter1d
h = sys.argv[1] if len(sys.argv) > 1 else "G504"; u, v, Af, Ab = FB.maps(h); W = [w for w in C.plan(h) if w["axis"] == "x"]; lim, M = R.draw(u, v, Af, Ab)
import villa as V
A = np.maximum(Af, Ab); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); Dp = v[-1] + .6
got = {}
for k, p in M: got.setdefault(k, []).append(p)
tall = [q for q in V.FURNITURE if q["cls"] not in ("door", "gate", "car") and q["box"][4] < 2.35 and q["box"][5] > 1.95]  # only what crosses the antenna rows 2.0 to 2.3 m
print(f"{h}: limit {lim:.1f} dB against the outer wall; house depth {float(V.OUT['depth']):.2f} m")
for w in W:
    I = [k for k in range(len(u)) if w["a"] < u[k] < w["b"] and not C.near(np.array([u[k]]), w["doors"], 0)[0]]
    if not I: continue
    jw = (v >= w["at"] - .35) & (v <= w["at"] + .35); rows = []
    for k in I:
        shown = k in got and (np.abs(np.array(got[k]) - w["at"]) <= .2).any()
        lf, lb = Af[k, jw].max(), Ab[k, jw].max(); best = max(lf, lb); side = "front" if lf >= lb else "back"
        walls_f = sum(o is not w and o["a"] < u[k] < o["b"] and o["at"] < w["at"] and not C.near(np.array([u[k]]), o["doors"], 0)[0] for o in W)
        walls_b = sum(o is not w and o["a"] < u[k] < o["b"] and o["at"] > w["at"] and not C.near(np.array([u[k]]), o["doors"], 0)[0] for o in W)
        def cover(lo, hi): return any(q["box"][0] - .05 < u[k] < q["box"][1] + .05 and q["box"][3] > lo and q["box"][2] < hi for q in tall)
        ff, fb = cover(0, w["at"] - .06), cover(w["at"] + .06, float(V.OUT["depth"]))
        why = "shown" if shown else "under the limit" if best <= lim else "over limit, no depth peak there" if not (pk[k, jw] & (A[k, jw] > lim)).any() else "over limit and a peak, dropped (run under 0.8 m or depth off)"
        rows.append((why, best, lf, lb, walls_f, walls_b, ff, fb, u[k]))
    n = len(rows); print(f"\n{w['name']} at {w['at']:.2f} m from the front ({float(V.OUT['depth']) - w['at']:.2f} from the back), {n*.1:.1f} m without doors, along {w['a']:.1f} to {w['b']:.1f}")
    for why in ("shown", "under the limit", "over limit, no depth peak there", "over limit and a peak, dropped (run under 0.8 m or depth off)"):
        g = [r for r in rows if r[0] == why]
        if not g: continue
        a = np.array([[r[1], r[2], r[3]] for r in g]); 
        print(f"  {why:62s} {len(g)*.1:4.1f} m | echo median front {np.median(a[:,1]):6.1f} back {np.median(a[:,2]):6.1f} dB | walls in front from front {np.mean([r[4] for r in g]):.1f}, from back {np.mean([r[5] for r in g]):.1f} | tall furniture in the way: front {np.mean([r[6] for r in g]):.0%}, back {np.mean([r[7] for r in g]):.0%}, both {np.mean([r[6] and r[7] for r in g]):.0%} | along {min(r[8] for r in g):.1f} to {max(r[8] for r in g):.1f}")
# hall1 split by what stands between each side and the wall
w = next(o for o in W if o["name"] == "g_x_hall1") if h == "G504" else None
if w:
    I = [k for k in range(len(u)) if w["a"] < u[k] < w["b"] and not C.near(np.array([u[k]]), w["doors"], 0)[0]]; jw = (v >= w["at"] - .35) & (v <= w["at"] + .35); D = float(V.OUT["depth"])
    print("\ng_x_hall1: each place, each side, by what stands between that side and the wall (level of the wall's echo, dB; limit %.1f)" % lim)
    for side, S_, lo, hi, front in (("front", Af, 0., w["at"] - .06, True), ("back", Ab, w["at"] + .06, D, False)):
        g = {}; names = {}
        for k in I:
            wl = [o["name"] for o in W if o is not w and o["a"] < u[k] < o["b"] and (o["at"] < w["at"]) == front and not C.near(np.array([u[k]]), o["doors"], 0)[0]]
            fu = [q["name"] for q in tall if q["box"][0] - .05 < u[k] < q["box"][1] + .05 and q["box"][3] > lo and q["box"][2] < hi]
            key = "nothing" if not wl and not fu else "a wall only" if wl and not fu else "tall furniture only" if fu and not wl else "wall and furniture"
            g.setdefault(key, []).append(S_[k, jw].max())
            for n in wl + fu: names[n] = names.get(n, 0) + .1
        for key, a in sorted(g.items()):
            a = np.array(a); print(f"  {side:5s} {key:20s} {len(a)*.1:4.1f} m | median {np.median(a):6.1f} | over the limit {np.mean(a > lim):.0%}")
        print(f"  {side:5s} in the way, metres of wall covered:", {n: round(x, 1) for n, x in sorted(names.items(), key=lambda t: -t[1])})
# along the walk, every 0.5 m: the wall's echo from the front, and what else is there
if w:
    fac = next(o for o in V.WALLS if o["name"] == "facade"); print("\nalong (m) | hall1 echo from front, dB | at the outer wall there | rays cross")
    for k in I[::5]:
        x = u[k]; o = "window" if any(q[0] <= x <= q[1] for q in fac.get("windows", [])) else "door" if any(q[0] <= x <= q[1] for q in fac.get("doors", [])) else "plain"
        inway = [o_["name"] for o_ in W if o_ is not w and o_["a"] < x < o_["b"] and o_["at"] < w["at"]] + [q["name"] for q in tall if q["box"][0] - .05 < x < q["box"][1] + .05 and q["box"][2] < w["at"] - .06]
        ends = [o_["name"] for o_ in V.WALLS if o_["axis"] == "y" and o_["z"][0] < .1 and o_.get("grp") == "in" and abs(o_["at"] - x) <= .3 and o_["a"] < w["at"]]
        print(f"  {x:5.1f} | {Af[k, jw].max():6.1f} | {o:6s} | {', '.join(inway) or '-'}{' | along a side wall: ' + ', '.join(ends) if ends else ''}")
