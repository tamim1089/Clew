"""Draw the fake building (both floors) with truck rows and people: results/e3/e3_building.png."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import building as B
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, (z, title) in zip(axs, [(1.5, "ground floor (slice z = 1.5 m)"), (4.5, "first floor (slice z = 4.5 m)")]):
    for b in B.boxes():
        if b["name"] in ("slab1", "roof") or not (b["min"][2] <= z <= b["max"][2]):
            continue
        c = "0.25" if b["mat"] == "concrete" else "firebrick"
        ax.add_patch(plt.Rectangle(b["min"][:2], b["max"][0] - b["min"][0], b["max"][1] - b["min"][1], fc=c, ec="none"))
    for p in B.PEOPLE:
        x0, x1, y0, y1, z0, z1 = p["box"]
        if z0 <= z <= z1:
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="orange")); ax.text(x1 + 0.1, y1, p["name"].split("_")[0], fontsize=8)
    if z == 4.5:
        ax.add_patch(plt.Rectangle((4.0, 5.0), 2.5, 3.0, fc="none", ec="0.5", ls="--")); ax.text(4.1, 7.6, "stair hole", fontsize=7)
    s = 3.0
    ax.plot([-s, 12 + s, 12 + s, -s, -s], [-s, -s, 8 + s, 8 + s, -s], c="tab:blue", lw=1)
    ax.text(4.5, -2.7, "truck rows 3 m out: transmitters every 1 m, receivers every 5 cm", fontsize=7, color="tab:blue")
    if z == 1.5:
        ax.annotate("front door (drone entry)", (2.5, 0), (3.5, -1.6), fontsize=7, arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(-3.5, 15.5); ax.set_ylim(-3.5, 11.5); ax.set_aspect("equal"); ax.set_title(title, fontsize=9)
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
fig.suptitle("E3 fake building: 12 m x 8 m, two floors; dark = 25 cm concrete, red = 12 cm brick", fontsize=10)
fig.tight_layout(); fig.savefig("results/e3/e3_building.png", dpi=110)
print("ok")
