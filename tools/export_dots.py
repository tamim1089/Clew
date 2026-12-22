"""Export the radar readings of villa A as dots for the iPad page (simulated data).

kind 0: wall echoes. The facing-wall map of each pass (5 cm along the street, 2 cm in depth), placed at the pass's
        panel height, because a flat wall reflects at the height the panel is at (chest 1.3 and 2.0 m, pole 3.2 and 4.8 m).
kind 1: motion. The 3D motion image of the 10 s stops (0.3 m grid, 0.35 m in height), in dB over the empty-house threshold.
kind 2: corners. |HH - VV|^2 along the plan-search walls, in dB over the local noise floor (dual-pol walk).
Output: app/data/dots_A.bin, float32 rows (x, y, z, level 0..1, kind), and app/data/frames/901.json that points to it.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.argv = [sys.argv[0], "x"]; sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "lab")]
import numpy as np, oneside as O
import live as Lv
from scipy.ndimage import median_filter

rows = []
# kind 0: wall map per floor. Ground floor: the 1.3, 2.0 and 3.2 m passes summed (as plan_map "ground from chest+mast3");
# first floor: the 4.8 m pass. Each column scaled by its own noise floor (as O.detect), cells 8 dB or more over it kept.
maps = {}
for case, z0s in (("A_bnd_dir", (1.1, 1.8)), ("A_bnd_mast_dir", (3.0, 4.6))):   # chest passes and pole passes
    H, tx, rx, f = O.load(case); O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    for zlo in z0s:
        maps[zlo], ys, xc = O.wall_map(case, passes=(zlo,))
for z_draw, M in ((0.02, maps[1.1] + maps[1.8] + maps[3.0]), (3.52, maps[4.6])):     # drawn on each floor plane
    floor = np.median(M[:, (ys > 6.0) & (ys < 12.4)], axis=1, keepdims=True)
    db = 10 * np.log10(M / floor + 1e-30)
    i, j = np.nonzero((db > 8.0) & (ys[None, :] > -2.3))
    lvl = np.clip((db[i, j] - 8.0) / 32.0, 0, 1)
    rows.append(np.stack([xc[i], ys[j], np.full(len(i), z_draw), lvl, np.zeros(len(i))], 1))
    print(f"floor at z {z_draw}: {len(i)} wall dots", flush=True)
# kind 1: motion image of all stops
import time
P = Lv.People()                                   # coarse tables and the empty-house threshold, as the live view uses them
xs, ys, zs = np.arange(0.05, 15.0, 0.1), np.arange(0.05, 11.9, 0.1), np.arange(0.1, 6.9, 0.2)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); G = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
img = np.zeros(len(G)); t0 = time.time()
cache = os.path.join(O.DATA, "dots_motion_A.npy")
for (zlo, x0) in ([] if os.path.exists(cache) else P.tab):                           # same stop images as the live view (same seeds), sampled on a 0.1 m grid
    _, (prof, dL, m) = P.stop_image(zlo, x0, 1, 0)
    for c in range(0, len(G), 20000):
        img[c:c + 20000] += np.abs(O.sample(prof, dL, P.f[0], P.lengths(m, G[c:c + 20000])).sum(0)) ** 2
    print(f"  stop {x0} pass {zlo}: {time.time() - t0:.0f} s", flush=True)
img = np.load(cache) if os.path.exists(cache) else img; np.save(cache, img)
db = 10 * np.log10(img / P.thr + 1e-30); k = np.nonzero(db > 0.0)[0]                    # only cells over the alarm level
rows.append(np.stack([G[k, 0], G[k, 1], G[k, 2], np.clip(db[k] / 20.0, 0, 1), np.ones(len(k))], 1))
print(f"motion: {len(k)} voxels within 10 dB of the threshold or over it, {int((db > 0).sum())} over it", flush=True)
# kind 2: corner image along the plan walls
d = np.load(os.path.join(O.DATA, "pauli_A_polVH_st.npz")); n = np.load(os.path.join(O.DATA, "pauli_A_polVH_st_noise.npz"))
w = int(round(1.0 / (d["xs"][1] - d["xs"][0])))
fl = median_filter(n["dbl"], size=(2 * w + 1, 1), mode="nearest") + 1e-30
cdb = 10 * np.log10(d["dbl"] / fl + 1e-30)
X, Y = np.meshgrid(d["xs"], d["ys"], indexing="ij")
m = (cdb > 0) & np.isfinite(cdb) & (d["dbl"] > 0)
rows.append(np.stack([X[m], Y[m], np.full(m.sum(), 0.03), np.clip(cdb[m] / 15.0, 0, 1), np.full(m.sum(), 2.0)], 1))
print(f"corners: {m.sum()} cells over the noise floor", flush=True)

A = np.concatenate(rows).astype(np.float32)
out = os.path.join(ROOT, "app", "data"); os.makedirs(os.path.join(out, "frames"), exist_ok=True)
A.tofile(os.path.join(out, "dots_A.bin"))
pm = json.load(open(os.path.join(O.RES, "plan_map_A_nomult.json")))["ground from chest+mast3"]["best_plan"]
side = json.load(open(os.path.join(O.RES, "pauli_A.json")))["side_walls"]
D = pm["depth"]
walls = [dict(x0=0, y0=0, x1=15, y1=0, kind="facade")] + [dict(x0=a, y0=y, x1=b, y1=y, kind="facing") for y, a, b in pm["walls"]]
walls += [dict(x0=0, y0=D, x1=15, y1=D, kind="back"), dict(x0=0, y0=0, x1=0, y1=D, kind="end"), dict(x0=15, y0=0, x1=15, y1=D, kind="end")]
walls += [dict(x0=x, y0=a, x1=x, y1=b, kind="side") for x, a, b in side]
scene = dict(status="villa A, simulated readings after the full walk: chest and pole passes, 6 stops of 10 s",
             t_s=17.5, walker=dict(x=17.8, y=-3.0), scanned_to_x=15.0, floor_h=3.5, walls=walls, facade_openings=[],
             wall_runs=[], people=[], timing_ms={}, done=True, next_stop_x=None,
             dots=dict(file="dots_A.bin", n=int(len(A)), fields=["x", "y", "z", "level", "kind"],
                       kinds={"0": "wall echo, dB over its column noise floor (8 to 40); z 0.02 = ground floor, z 3.52 = first floor (plan view)", "1": "motion, dB over the empty-house alarm level (0 to 20)",
                              "2": "corner, dB over the noise floor (0 to 15)"}))
json.dump(scene, open(os.path.join(out, "frames", "901.json"), "w"))
print(f"wrote {len(A)} dots")
