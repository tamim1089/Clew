"""Level in a doorway against the wall beside it, by antenna row (G502 east, 1.0 m, yard removed, simulated). Door top is 2.1 m."""
import os, sys, inspect; os.environ.update(HARD="1", VILLA="G502", SIDE="east"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, neon_hood_reconstruct as H
src = inspect.getsource(H.focus_side_fullband)
a = 'a_dist = float(q["dist"])'; assert a in src
exec(src.replace(a, a + '\n    m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), H.__dict__)
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
for ZT in (2.0, 2.3):
    H.ZT = ZT; _, x, d, M, _ = H.focus_side_fullband("results/neon/raw_hollow_G502_east_d100_noext_fb40.npz", "G502", "east", add_thermal_noise=False)
    for w in V.WALLS:
        if w["name"] not in ("g_y_street0", "g_y_back0"): continue
        dp = 15 - w["at"] - 0.  ; j = np.abs(d - (dp + dO)) <= .15
        L = np.nanmax(M[:, j], 1); inD = np.any([(x > a + .2) & (x < b - .2) for a, b in w["doors"]], 0); onW = (x > w["a"]) & (x < w["b"]) & ~np.any([(x > a - .2) & (x < b + .2) for a, b in w["doors"]], 0)
        med = lambda s: float(np.nanmedian(L[s])) if np.isfinite(L[s]).any() else float("nan")
        print(f"row {ZT} m  {w['name']:12s} depth {dp:.2f} m: wall {med(onW):.1f} dB, inside doorway {med(inD):.1f} dB, doorway below wall by {med(onW)-med(inD):.1f} dB ({int((onW&np.isfinite(L)).sum())}/{int((inD&np.isfinite(L)).sum())} places)")
