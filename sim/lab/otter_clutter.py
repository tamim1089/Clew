"""What is behind-wall level made of? Same focusing as Crane's factory rule, receiver noise on against off, at walls and beside them. Practice houses, simulated.
Run: ... otter_clutter.py <G502|G503> <side>"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
h, s = sys.argv[1:3]; c = {"G502": .12, "G503": .26}[h]; W = [w for w in C.plan(h) if w["axis"] == "y"]; u = np.arange(.5, 11.0, .1); v = np.arange(.6, 14.4, .03)
src_noise = F.ns["focus_side_fullband"]
out = {}
for noise in (True, False):
    _, x, d, M, _ = src_noise(f"results/neon/raw_hollow_{h}_{s}_d100_noext_fb40.npz", h, s, add_thermal_noise=noise)
    col = lambda p, g: np.interp(g, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); out[noise] = np.array([col(p, 15. - v if s == "east" else v) for p in u]) - wall[:, None]
rows = {}
for w in W:
    pos = w["at"] + (c if s == "west" else -c); at = np.abs(v - pos) < .12; side_ = (np.abs(v - pos) > .5) & (np.abs(v - pos) < 1.2)
    for i in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0)):
        fr = sum(o is not w and o["a"] < u[i] < o["b"] and (o["at"] < w["at"] if s == "west" else o["at"] > w["at"]) for o in W)
        rows.setdefault(min(fr, 2), []).append([np.nanmax(out[n][i][m]) for n in (True, False) for m in (at, side_)])
for k in sorted(rows):
    a = np.nanmedian(np.array(rows[k]), 0); print(f"{h} {s}, {k}{'+' if k == 2 else ''} walls in front, {len(rows[k])*.1:.1f} m: at wall {a[0]:.1f} / beside {a[1]:.1f} dB with noise; {a[2]:.1f} / {a[3]:.1f} dB without noise", flush=True)
