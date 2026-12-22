"""Iso view of the simulated building as the radar sees it from outside (two trucks moved round all four sides).

Each 20 cm cube is scored against the true walls on a horizontal slice at antenna height (1.5 m and 4.5 m) and
extruded to 2.4 m wall height for the drawing. Red: true wall the radar found. Grey: true wall it missed.
Purple: a ghost (radar wall more than one cube from any true wall). People: true body box (orange) and the
strongest breathing detection (black). Data: noise-free Sionna RT, smooth walls, final agreement rule (walls_two).
Usage: python3 sim/figs/fig_iso.py <dir with sum_z*_all4_phys.npy and fused_z*_all4_phys.npy>
"""
import json, os, sys
import numpy as np
from scipy.ndimage import binary_dilation
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import building as B, e4_image as E, e10_specular as S
from figstyle import ACCENT, OK, OUT

MAPS = sys.argv[1]
H_WALL, LIFT = 2.4, {1.5: 0.0, 4.5: 5.6}       # first floor drawn 4.2 m up so the ground floor can be seen
GREY, GHOST = "#BDBDBD", OK["purple"]

fig = plt.figure(figsize=(7.16, 5.6))
ax = fig.add_subplot(111, projection="3d")
nx, ny = len(E.XE2) - 1, len(E.YE2) - 1
stats = {}
for z in (1.5, 4.5):
    pred = S.walls_two(np.load(f"{MAPS}/sum_z{z}_all4_phys.npy"), np.load(f"{MAPS}/fused_z{z}_all4_phys.npy"))
    true = E.truth(z)
    near_pred, near_true = binary_dilation(pred), binary_dilation(true)
    found, missed, ghost = true & near_pred, true & ~near_pred, pred & ~near_true
    r = E.score(pred, true); stats[z] = r
    filled = found | missed | ghost
    col = np.empty((nx, ny), dtype=object)
    col[found], col[missed], col[ghost] = ACCENT, GREY, GHOST
    z0 = LIFT[z]
    # cutaway: the two outer walls nearest the viewer (south y = 0, east x = 12) are drawn as a low stub
    xc = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc = 0.5 * (E.YE2[:-1] + E.YE2[1:])
    near = (yc < 0.3)[None, :] | (xc > 11.7)[:, None]
    X, Y, Z = np.meshgrid(E.XE2, E.YE2, [z0, z0 + 0.3, z0 + H_WALL], indexing="ij")
    vox = np.stack([filled, filled & ~near], axis=2)
    ax.voxels(X, Y, Z, vox, facecolors=np.stack([col, col], axis=2), edgecolor=None, linewidth=0, shade=True)
    ax.plot([0, 12, 12, 0, 0], [0, 0, 8, 8, 0], [z0] * 5, color="black", lw=0.6)   # floor outline
# people: true box and strongest detection on each floor
det = json.load(open(os.path.join(OUT, "..", "people", "detections.json")))
for p in B.PEOPLE:
    x0, x1, y0, y1, pz0, pz1 = p["box"]
    zf = 1.5 if pz0 < 3 else 4.5
    lift = LIFT[zf] - (0 if zf == 1.5 else 3.0)
    ax.bar3d(x0, y0, pz0 + lift, x1 - x0, y1 - y0, pz1 - pz0, color=OK["orange"], shade=True)
    if os.environ.get("ISO_PEOPLE", "1") == "0":            # detections exist for the south-and-north run only
        continue
    best = max((d for d in det if d["floor_z"] == zf), key=lambda d: d["confidence_db"])
    ax.plot([best["x"]] * 2, [best["y"]] * 2, [LIFT[zf], LIFT[zf] + 2.6], color="black", lw=1.2)
    ax.scatter([best["x"]], [best["y"]], [LIFT[zf] + 2.6], color="black", s=14, depthshade=False)
    stats[zf]["person_cm"] = np.hypot(best["x"] - (x0 + x1) / 2, best["y"] - (y0 + y1) / 2) * 100

ax.set_box_aspect((12, 8, 8.2)); ax.view_init(elev=34, azim=-58)
ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.set_zlim(0, 8.2)
ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8]); ax.set_zticks([])
ax.set_xlabel("x (m)", fontsize=8, labelpad=-4); ax.set_ylabel("y (m)", fontsize=8, labelpad=-4)
ax.tick_params(labelsize=7, pad=-2)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.set_pane_color((1, 1, 1, 0)); a.line.set_color((0, 0, 0, 0.3))
ax.grid(False)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (ACCENT, GREY, GHOST, OK["orange"])]
handles.append(plt.Line2D([], [], color="black", marker="o", ms=4, lw=0))
fig.legend(handles, ["wall the radar found", "wall it missed", "ghost wall", "person (true body)", "where the radar put the person"],
           loc="lower center", ncol=5, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.02))
fig.suptitle(f"Radar from outside finds {1 - stats[1.5]['missed_frac']:.0%} of ground-floor wall and "
             f"{1 - stats[4.5]['missed_frac']:.0%} upstairs", fontsize=11, y=0.985)
for i, z in enumerate((4.5, 1.5)):
    r = stats[z]
    fig.text(0.04, 0.915 - 0.03 * i, f"{'First' if z == 4.5 else 'Ground'} floor: {1 - r['missed_frac']:.0%} of wall found, "
             f"{r['ghost_frac']:.1%} ghost walls" + (f"; breathing person found {r['person_cm']:.0f} cm from the true position" if "person_cm" in r else ""),
             fontsize=8.5, ha="left")
fig.text(0.5, 0.075, "Simulated: Sionna RT ray tracing, 1 to 3 GHz, noise-free, smooth walls; " + os.environ.get("ISO_LAYOUT", "two trucks moved round all four sides") + ". "
         "20 cm cubes from a slice at 1.5 m and 4.5 m, drawn 2.4 m tall; first floor lifted 2.6 m and the south and east outer walls cut low to show the inside.",
         ha="center", fontsize=6.5, wrap=True)
fig.subplots_adjust(left=0, right=1, top=0.86, bottom=0.1)
os.makedirs(OUT, exist_ok=True)
name = os.environ.get("ISO_NAME", "iso_building")
fig.savefig(os.path.join(OUT, f"{name}.png"), dpi=200, facecolor="white")
print({z: (stats[z]["missed_frac"], stats[z]["ghost_frac"]) for z in stats})
