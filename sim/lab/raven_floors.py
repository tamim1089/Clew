"""Raven: how the echo of a ground wall (0 to 3 m) and an upstairs wall (3.5 to 6.5 m) changes with antenna height from 20 m. Calculated prediction, then checked on the simulated far files.
Model: a flat wall sends back the part of it around the antenna's own height (Fresnel strip, v = (z - h) sqrt(4 / (lambda R))); below the garden wall line the path pays the knife edge, at most 25 dB two ways.
Levels are printed against the house's own face (0 to 7 m) from the same height, as in Crane's maps. No ground bounce, no roof, no floor slab.
  python sim/lab/raven_floors.py predict
  python sim/lab/raven_floors.py check results/neon/raw_hollow_G502_west_far20_{pole,low,drone}.npz"""
import sys, os, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
lam = .0937; R0 = 20.; H = 1.96; F = 22.49
def J(v): return np.where(v <= -.78, 0., 6.9 + 20 * np.log10(np.sqrt((v - .1) ** 2 + 1) + np.maximum(v, -.78) - .1))
def strip(h, z1, z2, R):
    z = np.arange(z1, z2, .002); v = (z - h) * np.sqrt(4 / (lam * R))
    line = h + (z - h) * R0 / R; vg = (H - line) * np.sqrt(2 * R / (lam * R0 * (R - R0))); loss = np.minimum(2 * J(vg), 25.)
    return 20 * np.log10(abs(np.sum(np.exp(-.5j * np.pi * v ** 2) * 10 ** (-loss / 20)) * (v[1] - v[0]) / (1 - 1j)) + 1e-9)
if sys.argv[1] == "predict":
    for R in (24.5, 30., 37.):
        print(f"wall {R - F:.1f} m inside: height | ground wall | upstairs wall | ground minus upstairs (dB against the face)")
        for h in (1.5, 2.3, 2.8, 4.5, 6.0):
            f = strip(h, 0, 7, F); g = strip(h, 0, 3, R) - f; u = strip(h, 3.5, 6.5, R) - f
            print(f"   {h:3.1f} m | {g:+6.1f} | {u:+6.1f} | {g - u:+6.1f}")
else:
    import importlib, crane_far_score as S
    for p in sys.argv[2:]:
        kind = p.rsplit("_", 1)[1][:-4]; u, v, deep, flip, A0, Az, z0, g = S.one(p, "G502", "west"); import villa as V
        ups = [w for w in V.WALLS if w.get("grp") == "in" and w["axis"] == "y" and w["z"][0] > 3]; gr = [w for w in V.WALLS if w.get("grp") == "in" and w["axis"] == "y" and w["z"][0] < .1]
        def lev(W, shift=0.):
            q = []
            for w in W:
                m = (v >= w["at"] + shift - .1) & (v <= w["at"] + shift + .35)
                for i in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~np.any([(u > a) & (u < b) for a, b in w["doors"]] + [np.zeros(len(u), bool)], 0)):
                    x = Az[i, m]; x = x[x > -900]
                    if len(x): q.append(x.max())
            return float(np.median(q)) if q else float("nan")
        print(f"{kind}: ground walls {lev(gr):.1f} dB (same walls moved 1.0 m: {lev(gr, -1.):.1f}) | upstairs walls {lev(ups):.1f} dB (moved: {lev(ups, -1.):.1f}) | depths ground {[round(w['at'], 1) for w in gr]} upstairs {[round(w['at'], 1) for w in ups]}")
