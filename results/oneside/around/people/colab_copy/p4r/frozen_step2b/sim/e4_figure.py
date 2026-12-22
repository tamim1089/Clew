"""Readable E4 figure: per floor a 2 x 3 grid (rows: intra / multi pairs; columns: no
compensation / delay / delay + gain), fixed -12 dB rule, true walls in cyan."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e4_image as E
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
res = json.load(open(os.path.join(E.OUT, "e4.json")))
xc2 = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc2 = 0.5 * (E.YE2[:-1] + E.YE2[1:])
for z in (1.5, 4.5):
    true = E.truth(z)
    fig, axs = plt.subplots(2, 3, figsize=(13, 6.4))
    for i, mode in enumerate(("intra", "multi")):
        for j, comp in enumerate(("none", "phys", "amp")):
            img = np.load(os.path.join(E.OUT, f"img_z{z}_{mode}_{comp}.npy"))
            _, db = E.walls_from_image(img)
            ax = axs[i, j]
            im = ax.imshow(db.T, origin="lower", extent=[E.XE2[0], E.XE2[-1], E.YE2[0], E.YE2[-1]], cmap="magma", vmin=-40, vmax=0)
            ax.contour(xc2, yc2, true.T.astype(float), levels=[0.5], colors="c", linewidths=0.7)
            r = res[f"z{z}_{mode}_{comp}_global"]
            name = {"none": "no compensation", "phys": "delay compensation", "amp": "delay + 31 dB gain"}[comp]
            ax.set_title(f"{mode} pairs, {name}\nerror {r['wall_error_cm']} cm, missed {r['missed_frac']:.0%}, ghosts {r['ghost_frac']:.0%}", fontsize=9)
            ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    fig.colorbar(im, ax=axs, fraction=0.02, label="image strength (dB below maximum)")
    fig.suptitle(f"E4 back-projection, floor slice z = {z} m (simulated). Cyan = true walls.", fontsize=11)
    fig.savefig(os.path.join(E.OUT, f"e4_grid_z{z}.png"), dpi=100)
print("ok")
