"""Card time of one scan window: which programs take it, and what do receivers cost that no pair uses? Simulated.
Usage: VILLA=G501 SIDE=back HARD=1 ... python sim/lab/window_cost.py"""
import os, sys, time, collections; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, drjit as dr, walk_hollow as W, around as A
side = os.environ["SIDE"]; os.environ["VILLA"] += f"_cost_{os.getpid()}"; W.YAW_DEG = A.YAW[side]; xml, objs = W.build("A_bnd"); Z = (2.0, 2.3); X = 5.1; R = {}
allrx = np.arange(-1.5 + W.RX_DX / 2, 20, W.RX_DX)
def window(lo, hi):
    r = [(a, -A.DIST, z) for z in Z for a in allrx if lo - 1e-9 <= a <= hi + 1e-9]; H, _ = W.run_split(xml, objs, [(*q, "p") for q in A.to_house(side, [(X, -A.DIST, z) for z in Z])], [(*q, "p") for q in A.to_house(side, r)], 8, int(os.environ["RAYS"])); return np.array(r), H
window(X - W.PANEL_W, X + W.PANEL_W)                                                    # compiles
dr.set_flag(dr.JitFlag.KernelHistory, True)
for name, hi in (("as the scan does", X + .4 + W.PANEL_W), ("only used pairs", X + W.PANEL_W), ("as the scan does", X + .4 + W.PANEL_W), ("only used pairs", X + W.PANEL_W)):
    dr.kernel_history_clear(); s = time.time(); r, H = window(X - W.PANEL_W, hi); s = time.time() - s; h = dr.kernel_history(); R[name] = {(round(q[0], 3), q[2]): H[i] for i, q in enumerate(r)}
    print(f"{name}: {len(r)} receivers, {s:.1f} s wall, {sum(float(k['execution_time']) for k in h) / 1000:.1f} s on the card, paths {W.PATH_COUNT[-1][0]:,}", flush=True)
    c = collections.defaultdict(lambda: [0, 0., 0, 0])
    for k in h: q = c[(str(k["type"]).split(".")[-1], str(k.get("hash", ""))[:10])]; q[0] += 1; q[1] += float(k["execution_time"]) / 1000; q[2] = max(q[2], int(k.get("size", 0) or 0)); q[3] = k.get("operation_count", 0)
    for k, q in sorted(c.items(), key=lambda z: -z[1][1])[:7]: print(f"    {k[0]:12s} {k[1]:10s} {q[0]:4d} times {q[1]:6.2f} s, size {q[2]:,}, operations {q[3]}")
a, b = R["as the scan does"], R["only used pairs"]; k = [q for q in b if q in a]; d = np.array([a[q] - b[q] for q in k]); n = np.array([a[q] for q in k])
print(f"same pairs in both: {len(k)}, difference {10 * np.log10((np.abs(d) ** 2).sum() / (np.abs(n) ** 2).sum()):.1f} dB of the whole signal"); print("ENDW")
