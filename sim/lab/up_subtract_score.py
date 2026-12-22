"""Score both copy subtractions on one villa: what is left on each neighbour copy where no wall is, and every real ground floor wall within 40 cm of a copy. High row. Levels in dB under the outer wall, summed over 2 m of walk. Simulated.
Version 1: one complex number per height pair for the side. Version 2: one per tone; "cannot tell" when the wall covers over half of the neighbour's stretch. The floor plan is used for scoring only.
A wall "comes out" when its middle level is 6 dB over the middle of the wall-free places and over their 95 % line, both at the wall's own depth (0.08 to 0.24 m behind its place in the plan: delay inside the walls).
Usage: VILLA=G502 python sim/lab/up_subtract_score.py"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from up_subtract import *; from up_subtract_test import match; from scan_small import wide
v, W, Dp = os.environ["VILLA"], 15., V.OUT["depth"]; P = dict(west=lambda q: q, east=lambda q: W - q, back=lambda q: Dp - q, front=lambda q: q)
for side in ("west", "east", "back", "front"):
    nb = V.OUT["neighbours"].get(side); fn = f"results/oneside/around/profile/{v}_{dict(front='boom').get(side, side)}.npz"
    if nb is None: print(side, "no neighbour"); continue
    if not os.path.exists(fn): print(side, "scan not home"); continue
    q = np.load(fn); A, x = wide(q["S"], q["x"]); d, f, a, n, zz = q["d"], q["f"] * 1e9, float(q["dist"]), nb["d"], q["z"]; F = tones(f); L = W if side in ("back", "front") else Dp; g = np.abs(d) < .3
    hi, lo = A[zz.min(1) > 2.5].astype(complex), A[zz.max(1) < 2.5].astype(complex); inn = (x > nb["a"] + .3) & (x < nb["b"] - .3); use = inn & (x > .5) & (x < L - .5); Ds = [c for c in (("d-a", n - a), ("d", n), ("2d-a", 2 * n - a)) if c[1] < d[-1] - .5]
    Y1 = hi; Y2 = hi; TH, TL = (spec(Z[:, :, g], d[g], F) for Z in (hi, lo))
    for _, D in Ds: Y1 = Y1 - subtract(Y1, x, d, f, D, 1, 0, (0,)); Y2 = Y2 - subtract_free(Y2, x, d, f, D, use=inn)
    print(f"\n{v} {side}: walk {a} m off, neighbour {n} m off, rays {q['rays']}, share {q['ray_share']}, seams {q['seams']}")
    walls = [(w, P[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ("x" if side in ("back", "front") else "y")]
    def lev(Z, e): k = np.abs(d - e.mean()) < .7; return match(Z[:, :, k], x, d[k], F, TL if Z is lo else TH, e)
    for nm, D in Ds:
        e = D + np.arange(-.04, .041, .02); near = np.zeros(len(x), bool)
        for w, p in walls:
            if abs(p + .14 - D) < .4: near |= (x > w["a"] - .5) & (x < w["b"] + .5)
        fr = use & ~near
        print(f"  copy {nm} at {D:.2f} m, {fr.sum()} wall-free places: " + ("; ".join(f"{t} {np.median(m):.0f} (95 %: {np.percentile(m, 95):.0f})" for t, m in ((t, lev(Z, e).max(1)[fr]) for t, Z in (("before", hi), ("version 1", Y1), ("version 2", Y2)))) if fr.any() else "none"))
        for w, p in walls:
            if abs(p + .14 - D) >= .4: continue
            e = p + np.arange(.08, .241, .02); on = use & (x > w["a"] + .3) & (x < w["b"] - .3)
            for u in w["doors"]: on &= ~((x > u[0] - .1) & (x < u[1] + .1))
            off = use & ~((x > w["a"] - .5) & (x < w["b"] + .5)); cov = ((x > w["a"]) & (x < w["b"]) & inn).sum() / inn.sum(); out = []
            for t, Z in (("low row", lo), ("before", hi), ("version 1", Y1), ("version 2", Y2)):
                m = lev(Z, e).max(1); s = f"{np.median(m[on]):.0f}" if on.any() else "no place"
                if off.any() and on.any(): b, c = np.median(m[off]), np.percentile(m[off], 95); s += f" against {b:.0f} (95 %: {c:.0f})" + ("" if np.median(m[on]) < max(b + 6, c) else " OUT")
                out.append(f"{t} {'cannot tell, ' if t == 'version 2' and cov > .5 else ''}{s}")
            print(f"    wall {w['name']} read at {p + .14:.2f} m ({100 * (p + .14 - D):+.0f} cm), covers {cov:.0%}, {on.sum()} places with, {off.sum()} without: " + "; ".join(out))
