"""Raven: crane_door_rows.py rerun on the low rows (0.5 to 1.5 m), west side. Garden and neighbour removed: these scans were traced without them (case A_nob)."""
import os, sys, inspect; os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, neon_hood_reconstruct as H
src = inspect.getsource(H.focus_side_fullband)
a = 'a_dist = float(q["dist"])'; assert a in src
exec(src.replace(a, a + '\n    m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), H.__dict__)
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
for ZT in (0.5, 0.8, 1.2, 1.5):
    H.ZT = ZT; _, x, d, M, _ = H.focus_side_fullband("results/neon/raw_hollow_G502_west_low_v1_base.npz", "G502", "west", add_thermal_noise=False)
    for w in V.WALLS:
        if w["name"] not in ("g_y_street0", "g_y_back0"): continue
        dp = w["at"]; j = np.abs(d - (dp + dO)) <= .15
        L = np.nanmax(M[:, j], 1); inD = np.any([(x > a + .2) & (x < b - .2) for a, b in w["doors"]], 0); onW = (x > w["a"]) & (x < w["b"]) & ~np.any([(x > a - .2) & (x < b + .2) for a, b in w["doors"]], 0)
        med = lambda s: float(np.nanmedian(L[s])) if np.isfinite(L[s]).any() else float("nan")
        print(f"row {ZT} m  {w['name']:12s} depth {dp:.2f} m: wall {med(onW):.1f} dB, inside doorway {med(inD):.1f} dB, doorway below wall by {med(onW)-med(inD):.1f} dB ({int((onW&np.isfinite(L)).sum())}/{int((inD&np.isfinite(L)).sum())} places)")
