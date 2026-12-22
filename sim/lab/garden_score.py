"""Score of garden_sub.py on one villa: what is left on the garden wall's copy lines over plain wall and over windows, and every real ground floor wall within 40 cm of a copy. Simulated. The floor plan is used for scoring only.
Copy lines: strongest value within 0.12 m, place by place (0.1 m steps), dB under the middle outer wall echo. Walls: outer wall echo as pattern, summed over 2 m, plain outer wall only; "OUT" = 6 dB over the wall-free middle and over their 95 % line.
Only antenna pairs with both heights 0.1 m or more under the garden wall's top.
SMALL=profile_hollow reads the hollow block answer.
Usage: VILLA=G502 python sim/lab/garden_score.py [0 = the rule, 1 or 2 = one order everywhere] [nowalls]"""
import os, sys, glob, re; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from garden_sub import *; from up_subtract_test import match
v, Dp, P_ = os.environ["VILLA"], V.OUT["depth"], int(sys.argv[1]) if len(sys.argv) > 1 else 0; place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); T_ = {}
for fn in sorted(glob.glob(f"results/oneside/around/{os.environ.get('SMALL', 'profile')}/{v}_*.npz")):
    n = re.sub(rf"^{v}_|\.npz$", "", os.path.basename(fn)); side = next((k for k in ("west", "east", "back", "front") if n.startswith(k)), "front"); q = np.load(fn); z = q["z"].astype(float); I = np.flatnonzero(z.max(1) <= V.BOUNDARY_H - .1)
    if not len(I): print(f"{v} {n}: garden wall lower than the antennas"); continue
    S, x, d, f, a, g = q["S"][I].astype(complex), q["x"], q["d"], q["f"] * 1e9, float(q["dist"]), V.GAPS[side]; z = z[I]; L = 15. if side in ("back", "front") else Dp; F = tones(f); C, E = clean(S, x, d, f, z, a, g, P_)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side)); ok = (x > .6) & (x < L - .6); near = lambda m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in o["windows"] if u[2] - .6 < z.max() and u[3] + .6 > z.min()] + [np.zeros(len(x), bool)], 0); door = np.any([(x > u[0] - .5) & (x < u[1] + .5) for u in o["doors"]] + [np.zeros(len(x), bool)], 0)
    if side == "front": door |= np.any([(x > u[0] - .5) & (x < u[1] + .5) for u in V.BOUNDARY["doors"]] + [np.zeros(len(x), bool)], 0)
    plain, win = ok & ~near(.5) & ~door, ok & near(.3) & ~door; lv = lambda A, D: 20 * np.log10(np.abs(A[:, :, np.abs(d - D) < .12].sum(-1)).max(2) + 1e-12); ref = np.median(lv(S, 0)[:, plain], axis=1)[:, None]
    print(f"{v} {n}: heights {sorted({round(float(q_), 2) for q_ in z.ravel()})}, plain {plain.sum()} places, window {win.sum()} places"); walls = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ("x" if side in ("back", "front") else "y")]
    for nm, D in (("GAP", g), ("2GAP-a", 2 * g - a), ("2GAP", 2 * g)):
        if D > d[-1] - .3: continue
        has = np.any([(x > w["a"] - .3) & (x < w["b"] + .3) for w, p in walls if abs(p + .16 - D) < .3] + [np.zeros(len(x), bool)], 0); s = f"  {nm:6s} at {D:.2f} m:"
        for t, m in (("plain", plain & ~has), ("window", win & ~has)):
            if m.sum() < 3: s += f" {t}: under 3 places;"; continue
            b, c = (lv(S, D) - ref)[:, m].ravel(), (lv(C, D) - ref)[:, m].ravel(); s += f" {t} {np.median(b):.0f} -> {np.median(c):.0f} (95 %: {np.percentile(b, 95):.0f} -> {np.percentile(c, 95):.0f});"; T_.setdefault((nm, t), []).append((b, c))
        print(s)
        if "nowalls" in sys.argv: continue
        TT = outer(S, d, F) * np.hanning(len(F) + 2)[1:-1][:, None]
        for w, p in walls:
            if abs(p + .16 - D) >= .4 or p + .5 > d[-1]: continue
            e = p + np.arange(.08, .241, .02); k = np.abs(d - e.mean()) < .7; on = plain & (x > w["a"] + .3) & (x < w["b"] - .3)
            for u in w["doors"]: on &= ~((x > u[0] - .1) & (x < u[1] + .1))
            off = plain & ~((x > w["a"] - .5) & (x < w["b"] + .5)); s = f"      wall {w['name']} read at {p + .16:.2f} m ({100 * (p + .16 - D):+.0f} cm), {on.sum()} places with, {off.sum()} without:"
            if on.sum() < 3: print(s + " too few places"); continue
            for t, A in (("before", S), ("after", C)):
                m = match(A[:, :, k], x, d[k], F, TT, e).max(1); s += f" {t} {np.median(m[on]):.0f}" + (f" against {np.median(m[off]):.0f} (95 %: {np.percentile(m[off], 95):.0f})" + (" OUT" if np.median(m[on]) >= max(np.median(m[off]) + 6, np.percentile(m[off], 95)) else "") if off.sum() >= 3 else " (nothing to compare with)") + ";"
            print(s)
for (nm, t), q in T_.items(): b, c = (np.concatenate(k) for k in zip(*q)); print(f"ALL {nm} {t}: {len(b)} values, {np.median(b):.0f} -> {np.median(c):.0f} dB, falls {np.median(b) - np.median(c):.0f}; 95 % line {np.percentile(b, 95):.0f} -> {np.percentile(c, 95):.0f}")
