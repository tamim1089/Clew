"""g_x_hall1 of G504: at each place, is the wall's own echo weak, or is the outer wall reference at that spot loud? By what is in the outer wall there. Simulated. No arguments."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
W = {w["name"]: w for w in C.plan("G504")}; w = W["g_x_hall1"]
import villa as V
Dp = float(V.OUT["depth"]); u = np.arange(.5, 14.5, .1)
I = [k for k in range(len(u)) if w["a"] < u[k] < w["b"] and not C.near(np.array([u[k]]), w["doors"], 0)[0]]
for side, outer, at, others in (("front", "facade", w["at"], lambda o: o["at"] < w["at"]), ("back", "back", Dp - w["at"], lambda o: o["at"] > w["at"])):
    _, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_G504_{side}_d100_noext_fb40.npz", "G504", side)
    o = next(q for q in V.WALLS if q["name"] == outer); g = {}
    print(f"\n{side}: windows {[(round(q[0],2), round(q[1],2), q[2:]) for q in o.get('windows', [])]} doors {[tuple(round(z,2) for z in q[:2]) for q in o.get('doors', [])]}")
    for k in I:
        col = M[np.argmin(np.abs(x - u[k]))]; ref = col[(d >= -.15) & (d <= .25)].max() if np.isfinite(col).any() else np.nan; raw = col[(d >= at - .35) & (d <= at + .35)].max()
        if not np.isfinite(raw): g.setdefault("masked (outer door)", []).append((np.nan, np.nan)); continue
        behind = any(q["axis"] == "x" and q is not w and q["a"] < u[k] < q["b"] and others(q) and not C.near(np.array([u[k]]), q["doors"], 0)[0] for q in W.values())
        dist = min([max(q[0] - u[k], u[k] - q[1], 0) for q in o.get("windows", [])] + [9])
        key = ("behind an inner wall" if behind else "no inner wall in front") + (", outer window within 0.4 m" if dist <= .4 else ", plain outer wall")
        g.setdefault(key, []).append((ref, raw))
    for key, a in sorted(g.items()):
        a = np.array(a); print(f"  {key:52s} {len(a)*.1:4.1f} m | reference {np.nanmedian(a[:,0]):6.1f} | wall echo itself {np.nanmedian(a[:,1]):6.1f} | difference {np.nanmedian(a[:,1]-a[:,0]):6.1f} dB") if np.isfinite(a).any() else print(f"  {key:52s} {len(a)*.1:4.1f} m")
# the missed metres of hall1 (both sides under the limit), sorted by what the stronger (front) side looks through
import claude_wall_rule as R, claude_wall_rule_fb as FB
uu, v, Af, Ab = FB.maps("G504"); lim, M = R.draw(uu, v, Af, Ab); jw = (v >= w["at"] - .35) & (v <= w["at"] + .35); got = {}
for k, p in M: got.setdefault(k, []).append(p)
fac = next(q for q in V.WALLS if q["name"] == "facade"); n = {}
for k in I:
    if k in got and (np.abs(np.array(got[k]) - w["at"]) <= .2).any(): key = "shown"
    elif max(Af[k, jw].max(), Ab[k, jw].max()) > lim: key = "over the limit, not drawn (run under 0.8 m or no peak)"
    else:
        inner = any(q["axis"] == "x" and q is not w and q["a"] < u[k] < q["b"] and q["at"] < w["at"] and not C.near(np.array([u[k]]), q["doors"], 0)[0] for q in W.values())
        door = Af[k, jw].max() < -900; win = any(q[0] - .4 <= u[k] <= q[1] + .4 for q in fac.get("windows", []) if q[2] < 2.4)
        key = "missed: front outer door (scorer masks it)" if door else "missed: an inner wall in front" if inner else "missed: looks through or beside a coated window" if win else "missed: plain spot, nothing in front"
    n[key] = n.get(key, 0) + .1
print("\nhall1,", round(len(I) * .1, 1), "m:", {k: round(x, 1) for k, x in n.items()})
