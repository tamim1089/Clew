"""E9 as cut-paper: (a) the shadow map painted on the ground-floor plan, with the ring around P1 labelled;
(b) to (d) the walls found by echo only, shadow only and both, painted on small copies of the plan."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import e4_image as E
import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt, label

D = os.path.join(P.INPUTS, "e4")
res = json.load(open(os.path.join(P.ROOT, "results/e9/e9.json")))
z = 1.5
x = np.load(os.path.join(D, f"rti_z{z}.npy"))
xc2 = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc2 = 0.5 * (E.YE2[:-1] + E.YE2[1:])

# rebuild the three wall masks exactly as e4_image.e9 does
img = np.load(os.path.join(D, f"img_z{z}_multi_phys.npy"))
pred_e, db = E.walls_from_image(img)
L_echo = np.clip((db - E.THR_DB) / 6.0, -2, 4)
xr = (x - np.median(x)) / (np.percentile(x, 95) - np.median(x) + 1e-9)
pred_f = (L_echo + np.clip(2.0 * (xr - 0.5), -2, 2)) > 0.0
lab_, n = label(pred_f)
for k in range(1, n + 1):
    ii, jj = np.nonzero(lab_ == k)
    if max(np.ptp(ii), np.ptp(jj)) * E.CUBE < 0.6:
        pred_f[lab_ == k] = False
pred_s = xr > 0.5
true = E.truth(z)
for name, pr in (("echo_only", pred_e), ("shadow_only", pred_s), ("fused", pred_f)):
    assert abs(E.score(pr, true)["missed_frac"] - res[f"z{z}"][name]["missed_frac"]) < 0.002, name


def outline_walls(ax, lw=0.5):
    for b in P.wall_boxes(z):
        ax.add_patch(plt.Rectangle(b["min"][:2], b["max"][0] - b["min"][0], b["max"][1] - b["min"][1], fc="none", ec=S.INK, lw=lw, zorder=4))


def missed_fn(pred):
    d = distance_transform_edt(~pred) * E.CUBE
    return lambda px, py: d[int(np.clip(np.searchsorted(E.XE2, px) - 1, 0, len(xc2) - 1)),
                            int(np.clip(np.searchsorted(E.YE2, py) - 1, 0, len(yc2) - 1))] > 0.30


import matplotlib.patheffects as pe
halo = [pe.withStroke(linewidth=2.2, foreground="white")]
fig = plt.figure(figsize=(S.COL2, 4.5))
a = fig.add_axes([0.065, 0.18, 0.56, 0.67]); a.set_anchor("NW")
a.set_xlim(-0.7, 12.7); a.set_ylim(-0.7, 10.0); a.set_aspect("equal")
im = a.imshow(x.T, origin="lower", cmap=S.IMG, vmin=0, vmax=np.percentile(x, 99), interpolation="nearest",
              extent=[E.XE2[0], E.XE2[-1], E.YE2[0], E.YE2[-1]], zorder=1)
outline_walls(a)
p1 = B.PEOPLE[0]["box"]; cx, cy = (p1[0] + p1[1]) / 2, (p1[2] + p1[3]) / 2
P.person(a, B.PEOPLE[0], label=False)
a.add_patch(plt.Circle((cx, cy), 0.75, fc="none", ec=S.SOFT, lw=1.0, ls=(0, (3, 2)), zorder=6))
P.lab(a, "ring of loss around P1", (cx - 0.35, cy + 0.68), (cx - 0.5, 9.35), ha="right", va="center")
a.set_xticks([0, 4, 8, 12]); a.set_yticks([0, 4, 8]); a.spines["left"].set_bounds(-0.7, 8.7)
P.ruler(a, x=True, y=True, xlabel="East (m)", ylabel="North (m)")
a.text(0.0, 1.02, f"(a) Shadow map, {res['z1.5']['lines']:,} truck-to-truck links:\nspeckle, no wall lines", transform=a.transAxes, fontsize=9, va="bottom")
cax = fig.add_axes([0.46, 0.03, 0.18, 0.016])
c = fig.colorbar(im, cax=cax, orientation="horizontal"); c.outline.set_linewidth(0.6); c.ax.tick_params(labelsize=9, width=0.6, length=2)
cax.set_title("loss per 20 cm cube (dB, fitted)", fontsize=9, loc="left", pad=2)

rows = [("echo_only", "(b) Echo only", pred_e), ("shadow_only", "(c) Shadow only", pred_s), ("fused", "(d) Echo + shadow", pred_f)]
for k, (key, name, pr) in enumerate(rows):
    ax = fig.add_axes([0.675, 0.635 - k * 0.262, 0.18, 0.20]); ax.set_anchor("SW")
    ax.set_xlim(-0.6, 12.6); ax.set_ylim(-0.6, 8.6); ax.set_aspect("equal")
    P.plan(ax, z, missed=missed_fn(pr), step=P.step_for(ax, 0.025), seed=k)
    ii, jj = np.nonzero(pr)
    for i, j in zip(ii, jj):
        ax.add_patch(plt.Rectangle((xc2[i] - 0.09, yc2[j] - 0.09), 0.18, 0.18, fc=S.ACCENT, ec="none", zorder=5))
    r = res[f"z{z}"][key]
    P.ruler(ax, x=False, y=False)
    ax.text(0.0, 1.06, f"{name}: missed {r['missed_frac']:.0%}, ghosts {r['ghost_frac']:.0%}", transform=ax.transAxes, fontsize=9, va="bottom")
f = res[f"z{z}"]["fused"]["missed_frac"]
P.title(fig, f"Adding shadow mode made it worse: fused misses {f:.0%} of walls",
        "Red cubes: called wall. Dashed: true wall with no cube within 30 cm. Black outlines in (a): true walls.", dy=0.045)
P.foot(fig, "Ground floor, simulated (Sionna RT). Shadow map: Tikhonov fit of signal lost on each link, smoothing weight from the plan 5.8 rule.")
p = S.save(fig, "e9_shadow")
r1, r4 = res["z1.5"], res["z4.5"]
with open(os.path.join(S.OUT, "captions_e9.md"), "w") as fh:
    fh.write(f"- e9_shadow.png: The shadow map painted on the plan is speckle with no wall lines; its clearest feature is a ring of loss around "
             f"person P1. Ground floor: echo only misses {r1['echo_only']['missed_frac']:.0%} of wall (ghosts {r1['echo_only']['ghost_frac']:.0%}), "
             f"shadow only {r1['shadow_only']['missed_frac']:.0%} ({r1['shadow_only']['ghost_frac']:.0%}), echo + shadow "
             f"{r1['fused']['missed_frac']:.0%} ({r1['fused']['ghost_frac']:.0%}). First floor echo + shadow misses {r4['fused']['missed_frac']:.0%}. Simulated.\n")
print(p)
