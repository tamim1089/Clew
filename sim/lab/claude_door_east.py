"""Claude 2026-12-22 21:06, written before looking at the east low scan with it.
Question: does the doorway dip at 0.5 and 0.8 m, seen at two doorways from the west, come back at two other doorways from the east (G502, yard in, leaf shut)?
Prediction: 1.4 m doorway at 1.6 m depth dips 10 dB (70 % sure it is over 6), 0.7 m doorway at 3.7 m dips 5 dB (45 % sure it is over 6).
Dead if the median dip of the four values (two doorways, rows 0.5 and 0.8 m) is under 6 dB.
Control: the same dip measured at every other place along solid wall with a window as wide as the doorway. A dip counts only if fewer than 10 % of solid places dip as deep."""
import os, sys, inspect
side, raw = sys.argv[1], sys.argv[2]
os.environ.update(HARD="1", VILLA="G502", SIDE=side); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, neon_hood_reconstruct as H
src = inspect.getsource(H.focus_side_fullband); a = 'a_dist = float(q["dist"])'; assert a in src
exec(src.replace(a, a + '\n    m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), H.__dict__)
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
yE = float(np.max(np.array([w["at"] for w in V.WALLS if w["name"].startswith("g_y")]))); Y = float(os.environ.get("YEAST", 15.0))
P = {"west": [("g_y_street0", 0), ("g_y_back0", 0)], "east": [("g_y_street0", 0), ("g_y_back0", 0)]}[side]
for ZT in [float(z) for z in os.environ.get("ROWS", "0.5 0.8").split()]:
    H.ZT = ZT; _, x, d, M, _ = H.focus_side_fullband(raw, "G502", side, add_thermal_noise=False)
    if ZT == 0.5: print("walk", round(float(x.min()), 2), "to", round(float(x.max()), 2), "depths to", round(float(d.max()), 2), "outer wall at", V.OUT if not hasattr(V.OUT, "shape") else V.OUT.tolist())
    for n, k in P:
        w = next(w for w in V.WALLS if w["name"] == n); dp = w["at"] if side == "west" else Y - w["at"]; j = np.abs(d - (dp + dO)) <= .15; L = np.nanmax(M[:, j], 1)
        l, r = w["doors"][k]; W = r - l; solid = (x > w["a"]) & (x < w["b"]) & ~np.any([(x > p - .2) & (x < q + .2) for p, q in w["doors"]], 0); med = lambda s: float(np.nanmedian(L[s])) if np.isfinite(L[s]).any() else np.nan
        wall = med(solid); dip = wall - med((x > l + .2) & (x < r - .2)); C = np.arange(w["a"] + W / 2, w["b"] - W / 2, .05); c = [wall - med((x > q - W / 2 + .2) & (x < q + W / 2 - .2)) for q in C if q + W / 2 < l or q - W / 2 > r]; c = np.array(c)
        print(f"{side} row {ZT} {n} depth {dp:.2f} m doorway {W:.2f} m wide: wall {wall:.1f} dB, dip {dip:.1f} dB; {np.mean(c >= dip) * 100 if len(c) else float('nan'):.0f} % of {len(c)} solid places dip as deep (their median {np.nanmedian(c) if len(c) else float('nan'):.1f})")
