"""E3 figure as cut-paper: both floors of the test building with the truck antenna rows and the two people."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(S.COL2, 3.35))
axs = [fig.add_axes([0.065, 0.13, 0.44, 0.79]), fig.add_axes([0.545, 0.13, 0.44, 0.79])]
for ax, (z, name) in zip(axs, [(1.5, "(a) Ground floor"), (4.5, "(b) First floor")]):
    ax.set_xlim(-3.6, 15.6); ax.set_ylim(-3.6, 12.2); ax.set_aspect("equal")
    P.plan(ax, z, step=P.step_for(ax, 0.025))
    P.trucks(ax)
    for p in B.PEOPLE:
        x0, x1, y0, y1, z0, z1 = p["box"]
        if z0 <= z <= z1:
            P.person(ax, p, side="left" if x0 > 6 else "below")
    ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8])
    P.ruler(ax, x=True, y=True, xlabel="East (m)", ylabel="North (m)" if z == 1.5 else None)
    ax.text(-3.4, 12.2, name, fontsize=9.5, va="top")
    if z == 4.5:
        ax.add_patch(plt.Rectangle((4.0, 5.0), 2.5, 3.0, fc="none", ec=S.INK, ls=(0, (2, 2)), lw=0.6))
        ax.text(5.25, 6.5, "stair\nhole", ha="center", va="center", fontsize=9)
        ax.set_yticklabels([])
a = axs[0]
P.lab(a, "front door\n(drone entry)", (2.5, -0.1), (2.5, -1.0), ha="center", va="top")
P.lab(a, "25 cm concrete", (8.5, -0.15), (8.5, -1.0), ha="center", va="top")
P.lab(a, "12 cm brick", (7.0, 3.5), (7.3, 2.4), ha="left", va="center")
a.text(6.0, 9.75, "truck row 3 m out: receiver every 5 cm,\ntransmitter (dot) every 1 m", ha="center", va="center", fontsize=9)
P.title(fig, "The test building: 12 × 8 m, two floors, one person on each")
P.foot(fig, "Model scene for E3 to E9 (Sionna RT), drawn to scale. Doors are the gaps in the walls.")
p = S.save(fig, "e3_building")
with open(os.path.join(S.OUT, "captions_e3.md"), "w") as fh:
    fh.write("- e3_building.png: The test building used in E3 to E9, to scale: 12 m by 8 m, two 3 m floors, 25 cm concrete outer walls, "
             "12 cm brick inner walls with door gaps, a stair hole, person P1 on the ground floor and P2 on the first. "
             "Truck antenna rows run 3 m outside every side. Model scene.\n")
print(p)
