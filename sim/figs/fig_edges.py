"""Whole-walk point image (first CLEAN round) with the model villa's walls on top, and the edges picked.
Usage: python sim/figs/fig_edges.py <out_case>   reads data/oneside/edges_<out_case>_img0.npz and results/oneside/edges_<out_case>.json
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import oneside as O, villa as V

OUT = sys.argv[1]
d = np.load(os.path.join(O.DATA, f"edges_{OUT}_img0.npz")); js = json.load(open(os.path.join(O.RES, f"edges_{OUT}.json")))
img, xs, ys = d["img"], d["xs"], d["ys"]
db = 10 * np.log10(img / img.max() + 1e-12)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 9})
fig, ax = plt.subplots(figsize=(7.0, 5.4), dpi=200)
im = ax.imshow(db.T, origin="lower", extent=(xs[0], xs[-1], ys[0], ys[-1]), cmap="Greys", vmin=-30, vmax=0, aspect="equal")
z = js["edges"][0]["z"] if js["edges"] else 1.3
for w in V.WALLS:
    for s0, s1, z0, z1 in V.wall_pieces(w):
        if z0 <= z <= z1:
            if w["axis"] == "x":
                ax.plot([s0, s1], [w["at"], w["at"]], color="#0050c8", lw=0.9)
            else:
                ax.plot([w["at"], w["at"]], [s0, s1], color="#0050c8", lw=0.9)
e = js["edges"]
if e:
    ax.scatter([p["x"] for p in e], [p["y"] for p in e], s=14, facecolors="none", edgecolors="#d0021b", lw=0.8, label="edges picked")
ax.set_xlabel("x along the street (m)"); ax.set_ylabel("y into the house (m)")
ax.set_xlim(0, 15); ax.set_ylim(0.35, 12)
fig.colorbar(im, ax=ax, label="point image, dB from max (simulated)", shrink=0.8)
ax.set_title(f"Whole-walk point image at z = {z} m, blue = model walls, red = edges picked")
out = os.path.join(os.path.dirname(HERE), "..", "results", "figures", "progress", f"edges_{OUT}.png")
fig.tight_layout(); fig.savefig(out); print(os.path.abspath(out))
