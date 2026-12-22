"""Check of the margin calculation on stored G503 scans: hidden wall against its surroundings in a low and a high slice of the band. Also the furniture share (G502 west low rows). Simulated.
Run: ... otter_subband.py band <west|east>   or   ... otter_subband.py furn"""
import sys, os, tempfile; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
u = np.arange(.5, 11.0, .1); v = np.arange(.6, 14.4, .03); T = tempfile.mkdtemp()
def levels(path, h, s, c, band=None, noise=True):
    if band:
        a = np.load(path); d = {n: a[n] for n in a.files}; k = (d["freqs"] >= band[0] - 1) & (d["freqs"] <= band[1] + 1); d["freqs"] = d["freqs"][k]; d["H_hollow"] = d["H_hollow"][:, k]; path = f"{T}/b.npz"; np.savez(path, **d)
    _, x, dd, M, _ = F.ns["focus_side_fullband"](path, h, s, add_thermal_noise=noise)
    col = lambda p, g: np.interp(g, dd, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    A = np.array([col(p, 15. - v if s == "east" else v) for p in u]) - np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])[:, None]
    W = [w for w in C.plan(h) if w["axis"] == "y"]; rows = {}
    for w in W:
        pos = w["at"] + (c if s == "west" else -c) + float(os.environ.get("MOVE", 0)); at = np.abs(v - pos) < .12; beside = (np.abs(v - pos) > .5) & (np.abs(v - pos) < 1.2)
        for i in np.flatnonzero((u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0)):
            fr = sum(o is not w and o["a"] < u[i] < o["b"] and (o["at"] < w["at"] if s == "west" else o["at"] > w["at"]) for o in W)
            rows.setdefault(min(fr, 2), []).append([np.nanmax(A[i][at]), np.nanmax(A[i][beside])])
    return {k: (np.nanmedian(np.array(r), 0), len(r) * .1) for k, r in sorted(rows.items())}
def show(tag, out):
    print(tag + " | " + " | ".join(f"{k} in front ({m:.1f} m): wall {a[0]:.1f}, beside {a[1]:.1f}, margin {a[0]-a[1]:+.1f} dB" for k, (a, m) in out.items()), flush=True)
if sys.argv[1] == "band":
    s = sys.argv[2]
    for name, b in (("1.6-4.8 GHz", None), ("1.6-2.6 GHz", (1.6e9, 2.6e9)), ("2.6-4.8 GHz", (2.6e9, 4.8e9))):
        show(f"G503 {s} {name}", levels(f"results/neon/raw_hollow_G503_{s}_d100_noext_fb40.npz", "G503", s, .26, b))
else:
    for name, var in (("with furniture", "v1_base"), ("no furniture", "v2_no_furn")):
        show(f"G502 west low rows, {name}", levels(f"results/neon/raw_hollow_G502_west_low_{var}.npz", "G502", "west", .12, noise=False))
