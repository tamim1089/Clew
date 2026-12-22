"""Furniture share of the level beside and at walls: G502 west low rows, house with and without furniture (stored scans, garden removed). Simulated. No arguments."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
W = [w for w in C.plan("G502") if w["axis"] == "y"]; u = np.arange(.5, 11.0, .1); v = np.arange(.6, 14.4, .03)
for tag, var in (("with furniture", "v1_base"), ("no furniture", "v2_no_furn")):
    _, x, d, M, _ = F.ns["focus_side_fullband"](f"results/neon/raw_hollow_G502_west_low_{var}.npz", "G502", "west", add_thermal_noise=False)
    col = lambda p, g: np.interp(g, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    A = np.array([col(p, v) for p in u]) - np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])[:, None]
    rows = {}
    for w in W:
        pos = w["at"] + .12; at = np.abs(v - pos) < .12; beside = (np.abs(v - pos) > .5) & (np.abs(v - pos) < 1.2)
        for i in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0)):
            fr = sum(o is not w and o["a"] < u[i] < o["b"] and o["at"] < w["at"] for o in W); rows.setdefault(min(fr, 1), []).append([np.nanmax(A[i][at]), np.nanmax(A[i][beside])])
    for k in sorted(rows):
        a = np.nanmedian(np.array(rows[k]), 0); print(f"G502 west low rows, {tag:14s}, {k} walls in front, {len(rows[k])*.1:.1f} m: at wall {a[0]:.1f} / beside {a[1]:.1f} dB")
