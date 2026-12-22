"""Edge echoes: the library's distance from the edge to the target against the repaired one (sim/s_fix.py), and what it does to a scan. Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=400000 python sim/lab/s_check.py"""
import os, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, walk as W, around as A, s_fix; os.environ["S_CHECK"] = "1"
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_s_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); rays = int(os.environ.get("RAYS", "400000"))
for x in (6.1, 9.1):
    t = [(x, -A.DIST, 2.0, "p")]; r = [(x + k, -A.DIST, 2.0, "p") for k in (-.225, .025, .225)]; H = {}
    for f in ("1", "0"):
        os.environ["S_FIX"] = f; b = time.time(); H[f] = W.run_window(xml, objs, [(*q, "p") for q in A.to_house(side, np.array([z[:3] for z in t]))], [(*q, "p") for q in A.to_house(side, np.array([z[:3] for z in r]))], 8, rays)[0][:, 0]; print(f"x {x} repaired {f}: {time.time() - b:.0f} s", flush=True)
    a, ap, s, sp, n, e = s_fix.CHECK[0]; s_fix.CHECK.clear(); e = e.astype(bool); print(f"  {len(e)} paths, {e.sum()} with an edge, largest number of touches {n.max()}")
    for k in range(1, int(n.max()) + 1):
        m = e & (n == k) & (s * sp > 0) & (a * ap > 0)
        if m.any(): g = 20 * np.log10(np.sqrt((s * sp * (s + sp))[m] / (a * ap * (a + ap))[m])); print(f"  {k} touches: {m.sum():6d} edge paths, distance right {np.median(s[m]):.2f} m, library {np.median(a[m]):.2f} m, equal in {np.mean(np.abs(a[m] - s[m]) < .01):.2f}; spreading alone changes the echo by {np.median(g):.1f} dB (middle), {np.percentile(g, 5):.1f} to {np.percentile(g, 95):.1f}")
    F = W.FREQS; w = np.hanning(len(F)); R = np.arange(0, 14, .02); K = np.exp(2j * np.pi * np.outer(R, F) * 2 / 299792458.); p = {f: (H[f].reshape(3, -1, len(F))[:, 0] * w) @ K.T for f in H}; top = np.abs(p["0"][:, np.abs(R - A.DIST) < .3]).max(); d = R - A.DIST
    for lo, hi in ((-.3, .3), (.5, 2), (2, 4), (4, 7), (7, 10)):
        m = (d >= lo) & (d < hi); L = lambda q: 20 * np.log10(np.sqrt((np.abs(q[:, m]) ** 2).mean()) / top + 1e-12); print(f"  {lo:4.1f} to {hi:4.1f} m deep: echo library {L(p['0']):6.1f} dB, repaired {L(p['1']):6.1f} dB, difference of the two {L(p['1'] - p['0']):6.1f} dB (0 = outer wall)")
