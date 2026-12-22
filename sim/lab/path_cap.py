"""Does the library's limit of paths per transmitter eat strong echoes? One window of the real walk (all its receivers), traced with several limits. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 RAYS=2000000 RAY_PASS=0.5 MAX_PATHS=1e6 python sim/lab/path_cap.py <x of the window> <lower height>
Prints the paths wanted per transmitter and the garden wall copy (depth GAP) against the outer wall, per height pair; geometry says about -27 dB at G501."""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, walk as W, around as A
if __name__ == "__main__":
    x, z = float(sys.argv[1]), float(sys.argv[2]); side = os.environ["SIDE"]; name = os.environ["VILLA"]; os.environ["VILLA"] += "_cap_" + "_".join(sys.argv[1:3] + [os.environ.get("MAX_PATHS", "1e6"), os.environ.get("RAYS", ""), os.environ.get("RAY_PASS", "0.5")]); W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd")
    rows = (z, z + .3); t = [(x, -A.DIST, q) for q in rows]; r = [(a, -A.DIST, q) for q in rows for a in np.arange(x - W.PANEL_W + .025, x + .4 + W.PANEL_W, W.RX_DX)]; s = time.time()
    H = np.asarray(W.run_window(xml, objs, [(*q, "p") for q in A.to_house(side, t)], [(*q, "p") for q in A.to_house(side, r)], 8, int(float(os.environ.get("RAYS", "200000"))))[0]); s = time.time() - s; H = H.reshape(len(r), len(t), -1)
    o_ = os.path.join(W.ROOT if hasattr(W, "ROOT") else ".", "results/oneside/around/stand/cap"); os.makedirs(o_, exist_ok=True); np.savez(os.path.join(o_, f"{name}_{side}_{x}_{z}_{os.environ.get('RAYS')}_{os.environ.get('RAY_PASS', '0.5')}_{W.MAX_PATHS}_{os.environ.get('SEED', 'x')}.npz"), H=H, t=t, r=r, want=W.PATH_COUNT[-1])
    F = W.FREQS; w = np.hanning(len(F) + 2)[1:-1]; d = np.arange(-.3, V.GAPS[side] + .6, .01); out = {}
    for j, p in enumerate(t):
        for i, q in enumerate(r):
            if abs(p[0] - q[0]) > W.PANEL_W: continue
            o = np.hypot(p[0] - q[0], p[2] - q[2]); e = np.abs(np.exp(2j * np.pi * np.outer(np.sqrt(o * o + 4 * (d + A.DIST) ** 2), F) / 299792458.) @ (w * H[i, j])); out.setdefault(tuple(sorted((p[2], round(q[2], 2)))), []).append(20 * np.log10(e[np.abs(d - V.GAPS[side]) < .25].max() / e[np.abs(d) < .2].max()))
    print(f"{name} {side} x {x} rays {os.environ.get('RAYS')} pass {os.environ.get('RAY_PASS', '0.5')} limit {W.MAX_PATHS:,}: wanted {W.PATH_COUNT[-1][0]:,} paths, {len(r)} receivers, {s:.0f} s | garden copy, dB: " + ", ".join(f"{k[0]}/{k[1]} m {np.median(v):.0f} ({min(v):.0f} to {max(v):.0f})" for k, v in out.items()), flush=True)
