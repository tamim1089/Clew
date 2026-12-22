"""Which antenna row shows which inner wall? Every ground floor inner wall that faces a side, in the 2.0/2.3 m row and the 2.9/3.2 m row, raw and after the frozen subtractions (garden wall: garden_sub.py for the 2 m row; neighbour: up_subtract.py version 1 for the 3 m row, as up_subtract_score.py does). Simulated; the floor plan is used for scoring only.
Visible = level at the wall (outer wall echo as pattern, summed over 2 m, plain outer wall only, as garden_score.py) 6 dB over the middle and over the 95 % line of the places without that wall. Wall read 0.08 to 0.24 m behind its place in the plan.
Control: the same question at depths 0.7 and 1.0 m before and behind each wall, over the same places, where no wall stands within 0.45 m: how often is "visible" said where nothing is? A copy or ground echo can be there: that is meant to count.
Usage: VILLA=G501 python sim/lab/wall_by_row.py"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract import subtract; from up_subtract_test import match; from scan_small import wide
v, Dp = os.environ["VILLA"], V.OUT["depth"]; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q); NAMES = ("2 m raw", "2 m cleaned", "3 m raw", "3 m cleaned"); ALL, CTL = [], []
def verdict(m, on, off):
    if on.sum() < 3 or off.sum() < 3: return None
    a, b, c = np.median(m[on]), np.median(m[off]), np.percentile(m[off], 95); return a, b, c, bool(a >= max(b + 6, c))
for side in ("west", "east", "back"):
    fn = f"results/oneside/around/profile/{v}_{side}.npz"
    if not os.path.exists(fn): print(side, "not home"); continue
    q = np.load(fn); z, x, d, f, a, g = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; S = q["S"].astype(complex); F = tones(f); L = 15. if side == "back" else Dp; ax = "x" if side == "back" else "y"; nb = V.OUT["neighbours"].get(side)
    lo, hi = z.max(1) < 2.5, (z.min(1) > 2.5) & (z.max(1) < 3.4); under = z[lo].max() <= V.BOUNDARY_H - .1; S2 = S[lo]; C2 = clean(S2, x, d, f, z[lo], a, g)[0] if under else S2
    S3, xw = wide(S[hi], x); C3 = S3; cop = [g, 2 * g - a, 2 * g]; nc = []
    if nb:
        nc = [nb["d"] - a, nb["d"], 2 * nb["d"] - a]
        for D in nc:
            if D < d[-1] - .5: C3 = C3 - subtract(C3, xw, d, f, D, 1, 0, (0,))
    o = next(w for w in V.WALLS if w["name"] == side); walls = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; wt = np.hanning(len(F) + 2)[1:-1][:, None]
    def plain(x, zz):
        k = (x > .6) & (x < L - .6)
        for u in o["windows"]:
            if u[2] - .6 < zz.max() and u[3] + .6 > zz.min(): k &= ~((x > u[0] - .5) & (x < u[1] + .5))
        for u in o["doors"]: k &= ~((x > u[0] - .5) & (x < u[1] + .5))
        return k
    rows = ((S2, x, plain(x, z[lo]), S2), (C2, x, plain(x, z[lo]), S2), (S3, xw, plain(xw, z[hi]), S3), (C3, xw, plain(xw, z[hi]), S3)); T = {id(R): outer(R, d, F) * wt for R in (S2, S3)}
    def ask(w, p):
        out = []
        for A, X, pl, R in rows:
            e = p + np.arange(.08, .241, .02); k = np.abs(d - e.mean()) < .7; on = pl & (X > w["a"] + .3) & (X < w["b"] - .3)
            if A is S2 or A is C2:                                                                       # doors end under the 3 m row
                for u in w["doors"]: on &= ~((X > u[0] - .1) & (X < u[1] + .1))
            off = pl & ~((X > w["a"] - .5) & (X < w["b"] + .5)); out.append(verdict(match(A[:, :, k], X, d[k], F, T[id(R)], e).max(1), on, off) if on.sum() >= 3 and off.sum() >= 3 else None)
        return out
    print(f"{v} {side}: garden wall copies {np.round(cop, 2)}, neighbour copies {np.round(nc, 2)}" + ("" if under else ", garden wall lower than the 2 m row"))
    for w, p in walls:
        if p + .5 > d[-1] or p < .3: continue
        r = ask(w, p); ng, nn = min(abs(p + .16 - c) for c in cop) < .4, any(abs(p + .16 - c) < .4 for c in nc); first = not any(q_ < p - .05 and w_["a"] < (w["a"] + w["b"]) / 2 < w_["b"] for w_, q_ in walls); ALL.append((ng, nn, first, r))
        print(f"   {w['name']:12s} at {p:5.2f} m {'garden ' if ng else '       '}{'neighb ' if nn else '       '}{'first ' if first else 'behind'} " + " | ".join(f"{n} " + ("-" if t is None else f"{t[0]:.0f} vs {t[1]:.0f} ({t[2]:.0f}){' OUT' if t[3] else ''}") for n, t in zip(NAMES, r)))
        for s in (-1., -.7, .7, 1.):
            if .4 < p + s < d[-1] - .5 and not any(abs(q_ - p - s) < .45 and w_["a"] < w["b"] and w_["b"] > w["a"] for w_, q_ in walls): CTL.append((min(abs(p + s + .16 - c) for c in cop) < .4, any(abs(p + s + .16 - c) < .4 for c in nc), None, ask(w, p + s)))
def tell(nm, L_): print(f"{nm:44s}" + " | ".join(f"{n} {sum(r[3][i] is not None and r[3][i][3] for r in L_)} of {sum(r[3][i] is not None for r in L_)}" for i, n in enumerate(NAMES)))
print("VISIBLE of those that can be compared"); tell("walls near a garden wall copy", [r for r in ALL if r[0]]); tell("walls near no garden wall copy", [r for r in ALL if not r[0]]); tell("walls near a neighbour copy", [r for r in ALL if r[1]]); tell("all walls", ALL); tell("all walls first in line", [r for r in ALL if r[2]]); tell("CONTROL, no wall there", CTL); tell("CONTROL near a garden wall copy", [r for r in CTL if r[0]])
