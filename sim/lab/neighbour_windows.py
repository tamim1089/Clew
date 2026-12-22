"""Coated windows in the neighbour's wall make its copies stronger over the width of the window. For every side with a neighbour: level of the copies (2.0/2.3 m row, all bands, single places) and of two depths in between, in front of the neighbour's ground floor windows against in front of its plain wall. Own windows and doors, corners and the 0.5 m round each window edge left out. Simulated.
Usage: VILLA=G502 python sim/lab/neighbour_windows.py"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from up_subtract import subtract
v = os.environ["VILLA"]; Dp = V.OUT["depth"]
for s in ("west", "east", "back"):
    n = V.OUT["neighbours"].get(s)
    if not n: print(v, s, "no neighbour"); continue
    q = np.load(f"results/oneside/around/profile/{v}_{s}.npz"); x, d, f, a = q["x"], q["d"], q["f"] * 1e9, float(q["dist"]); S = q["S"][q["z"].max(1) < 2.5].astype(complex); Y = S.copy(); cop = dict(zip(("d-a", "d", "2d-a"), (n["d"] - a, n["d"], 2 * n["d"] - a)))
    for D in cop.values():
        if D < d[-1] - .5: Y = Y - subtract(Y, x, d, f, D, 1, 0, (0,))
    N = next(w for w in V.BEHIND if w["name"] == f"next_{s[0]}"); W = [w[:2] for w in N["windows"] if w[2] < 2]; o = next(w for w in V.WALLS if w["name"] == s); L = 15. if s == "back" else Dp; near = lambda U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
    ok = (x > .6) & (x < L - .6) & ~near([w for w in o["windows"] if w[2] < 2.5], .5) & ~near(o["doors"], .5); inw = ok & near(W, -.1); off = ok & ~near(W, .5) & (x > n["a"] + .5) & (x < n["b"] - .5); beyond = ok & ((x > n["b"] + .5) | (x < n["a"] - .5))
    print(f"{v} {s}: neighbour windows {W}, places in front of one {inw.sum() / 10:.1f} m, plain neighbour wall {off.sum() / 10:.1f} m, no neighbour behind {beyond.sum() / 10:.1f} m")
    ref = 20 * np.log10(np.median(np.sqrt((abs(S[:, :, abs(d) < .2].sum(-1)) ** 2).mean(0)).max(1)[ok])); lev = lambda Q, D: 20 * np.log10(np.sqrt((abs(Q[:, :, abs(d - D) <= .1].sum(-1)) ** 2).mean(0)).max(1) + 1e-30) - ref
    for nm, D in cop.items():
        if D > d[-1] - .3 or inw.sum() < 3: continue
        t = [[np.median(lev(Q, D)[m]) if m.sum() > 2 else np.nan for m in (inw, off, beyond)] for Q in (S, Y)]; print(f"   {nm:5s} {D:5.2f} m: window {t[0][0]:5.1f}, plain {t[0][1]:5.1f}, step {t[0][0] - t[0][1]:+5.1f} dB, none behind {t[0][2]:5.1f} | neighbour taken out: {t[1][0]:5.1f}, {t[1][1]:5.1f}, step {t[1][0] - t[1][1]:+5.1f} dB")
    if inw.sum() >= 3 and off.sum() >= 3: g = np.arange(1.2, d[-1] - .5, .1); g = g[np.min([abs(g - c) for c in cop.values()], 0) > .4]; h = [np.median(lev(Y, D)[inw]) - np.median(lev(Y, D)[off]) for D in g]; print(f"   all other depths: middle step {np.median(h):+.1f} dB, 90 % {np.percentile(h, 90):+.1f}")
