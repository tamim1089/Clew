"""E6 as cut-paper: the drone path drawn as a thread through the building, coloured by its gap to the true walls,
with every wall crossing circled. (a) planned on the rebuilt E4 map, (b) planned on the true map."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from e6_path import gap_to_true, densify, X0, Y0, CUBE

r = json.load(open(os.path.join(P.ROOT, "results/e6/path.json")))
m = np.load(os.path.join(P.ROOT, r["map_file"]))
COL = [(0.15, S.ACCENT), (0.30, S.OK["purple"]), (99, S.SOFT)]
colour = lambda g: next(c for lim, c in COL if g < lim)

fig = plt.figure(figsize=(S.COL2, 4.0))
out = {}
for n, (key, name) in enumerate((("map_r0.3", "(a) Planned on the rebuilt map (E4)"), ("true_map_r0.3", "(b) Planned on the true map"))):
    ax = fig.add_axes([0.07 + n * 0.475, 0.11, 0.44, 0.74])
    ax.set_xlim(-3.4, 13.0); ax.set_ylim(-4.0, 10.6); ax.set_aspect("equal")
    P.plan(ax, 1.5, step=P.step_for(ax, 0.025), seed=n)
    P.trucks(ax, sides=(0,), lw=0.6)
    if n == 0:
        ii, jj = np.nonzero(m)
        for i, j in zip(ii, jj):
            ax.add_patch(plt.Rectangle((X0 + i * CUBE + 0.03, Y0 + j * CUBE + 0.03), CUBE - 0.06, CUBE - 0.06,
                                       fc="none", ec=S.INK, lw=0.4, zorder=2))
        P.lab(ax, "E4 map\ncubes", (-0.45, 4.3), (-3.3, 3.0), ha="left", fontsize=9)
    v = r["variants"][key]
    p = densify(v["waypoints"]); g = gap_to_true(p); gs = np.minimum(g[:-1], g[1:])
    seg = np.stack([p[:-1, :2], p[1:, :2]], axis=1)
    ax.add_collection(LineCollection(seg, colors=[colour(x) for x in gs], linewidths=2.2, capstyle="round", zorder=6))
    hit = (g <= 0).astype(int)
    starts = np.nonzero(np.diff(np.r_[0, hit]) == 1)[0]; ends = np.nonzero(np.diff(np.r_[hit, 0]) == -1)[0]
    for a, b in zip(starts, ends):
        ax.add_patch(plt.Circle(p[(a + b) // 2, :2], 0.45, fc="none", ec=S.INK, lw=0.8, zorder=7))
    out[key] = dict(crossings=len(starts), gap=float(g.min()), length=v["length_m"])
    if len(starts):
        c = p[(starts[1] + ends[1]) // 2]
        P.lab(ax, f"goes through\na wall {len(starts)} times", tuple(c[:2] + [0.35, -0.3]), (6.4, 1.5), va="center")
    else:
        k = np.argmin(g)
        ax.add_patch(plt.Circle(p[k, :2], 0.45, fc="none", ec=S.INK, lw=0.8, zorder=7))
        P.lab(ax, f"closest to a wall:\n{g[k]*100:.1f} cm", tuple(p[k, :2] + [0.35, -0.3]), (6.6, 1.4))
    P.person(ax, B.PEOPLE[0], side="below")
    ax.plot(*r["start"], "o", c=S.INK, ms=4, zorder=8)
    ax.text(r["start"][0] + 0.4, r["start"][1] - 0.3, "drone starts here", va="top", fontsize=9)
    ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8])
    P.ruler(ax, x=True, y=(n == 0), xlabel="East (m)", ylabel="North (m)" if n == 0 else None)
    ax.text(-3.3, 10.6, name, fontsize=9, va="top")
    ax.text(-3.3, 9.6, f"{v['length_m']:.1f} m long, planned in {v['astar_s']*1000:.0f} ms", fontsize=9, va="top")
nc, gp = out["map_r0.3"]["crossings"], out["true_map_r0.3"]["gap"] * 100
P.title(fig, f"Rebuilt-map path hits walls {nc} times; true-map gap {gp:.1f} cm",
        "Path colour = gap to the nearest true wall: red under 15 cm (drone radius), purple 15–30 cm, blue over 30 cm.", dy=0.065)
P.foot(fig, "Both paths keep 30 cm from the walls of their own map. Flight height 1.2 m, A* on a 5 cm grid. Simulated, drawn to scale.")
pth = S.save(fig, "e6_path")
with open(os.path.join(S.OUT, "captions_e6.md"), "w") as fh:
    fh.write(f"- e6_path.png: The drone path as a thread through the ground floor, coloured by its gap to the true walls. Planned on the "
             f"rebuilt E4 map ({out['map_r0.3']['length']} m) it goes through true walls {nc} times, because the map has no inner walls. "
             f"Planned on the true map with 30 cm inflation ({out['true_map_r0.3']['length']} m) its smallest gap is {gp:.1f} cm; at 20 cm "
             f"inflation the gap drops to {r['variants']['true_map_r0.2']['min_gap_true_m']*100:.1f} cm, under the 15 cm drone radius. Simulated.\n")
print(pth, out)
