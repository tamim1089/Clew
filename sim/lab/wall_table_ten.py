"""The ten window values of the wall table that lie above the seed difference, next to three levels at the same place and depth: seed difference, level in the scan, a first inner wall. dB under the outer wall's echo, all as rms over the depth part. Simulated windows; first wall calculated (wall_budget.py), its peak turned into the same rms.
Usage: VILLA=G502 python wall_table_ten.py"""
import os, sys, json, glob; sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("HARD", "1"); import numpy as np, villa as V; from wall_budget import slab, g
v = os.environ["VILLA"]; R = "results/oneside/around/profile"; PART = ((.5, 2), (2, 4), (4, 7)); f = np.linspace(1.6e9, 4.8e9, 321); amp = lambda q: 10 * np.log10(np.mean(abs(q) ** 2)); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1); C = 299792458.
u = np.arange(-1, 1, .005); h = np.hanning(321); en = (abs(np.exp(4j * np.pi * np.outer(u, f) / C) @ h / h.sum()) ** 2).sum() * .005                # energy of one wall echo with peak 1, in m
for p in sorted(glob.glob(f"{R}/rim_pairs_size_{v}_newwall_*.json")):
    for r in json.load(open(p)):
        for i, (a, b) in enumerate(PART):
            if not r["above_seed"][i]: continue
            low = r["row"] == "low rows"; q = f"{R}/{v}_{r['side']}{'low' if low else ''}.npz"; scan = "no home copy"; m = (a + b) / 2; D = V.DISTS[r["side"]]; first = amp(to ** 2 * ri) - amp(ro) - 20 * np.log10((D + m) / D)
            if os.path.exists(q):
                z = np.load(q); P = (z["S"] / np.maximum(z["n"], 1e-9)[:, :, None, None]).sum(-1); d, x = z["d"], z["x"]; rows = [k for k, t in enumerate(z["z"]) if max(t) < 2.4]; near = abs(x - r["x"]) <= .5; top = np.median(abs(P[rows][:, :, abs(d) < .1]).max(2)); s = (d >= a) & (d < b); lv = lambda k: 20 * np.log10(np.sqrt((abs(P[rows][:, k][:, :, s]) ** 2).mean(2)) / top); scan = f"{np.median(lv(near)):6.1f} here, {np.median(lv(x > -9)):6.1f} middle of the side"
            print(f"{v} {r['side']:5s} {r['x']:4.1f} {r['row']} {a}-{b} m: change {r['change'][i]:6.1f} | seed {r['seed'][i]:6.1f} | window level {r['echo'][i]:6.1f} | scan {scan} | first wall peak {first:6.1f}, as rms over the part {first + 10 * np.log10(en / (b - a)):6.1f}")
