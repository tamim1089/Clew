"""E10 final method (plan section 20, "E10 with two trucks"), drawn on the building plan.

Method: gain off ("phys"), ground-bounce echoes cut, each truck imaged on its own clock. Layer 1 (outer walls):
the per-truck images added (sum_*.npy). Layer 2 (interior): kept only where the two opposite trucks agree
(fused_*.npy). Wall cubes: e10_specular.walls_two(sum, fused). Adjacent trucks (south + east) have no
opposite pair, so that layout uses the added images and walls_runs (spec2_*_S+E_intra_phys.npy).
Inputs: results/figures/inputs/e10/final (copied from ~/clew/e4D/gated). Every map is rescored and must
match the json before it is drawn.

1. e10_mirror: both floors, two trucks moved round all four sides.
2. two_trucks: south + north, south + east, all four sides; both floors.
Red cubes: on a true wall (a true wall cell within 30 cm). Blue: ghosts. Dashed: true wall with no cube within 30 cm.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import e4_image as E
import e10_specular as SP
import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt

D = os.path.join(P.INPUTS, "e10", "final")
xc2 = 0.5 * (E.XE2[:-1] + E.XE2[1:]); yc2 = 0.5 * (E.YE2[:-1] + E.YE2[1:])
ROWS = {0: ((-3, -3), (15, -3)), 1: ((15, -2), (15, 10)), 2: ((15, 11), (-3, 11)), 3: ((-3, 10), (-3, -2))}
FLOOR = {1.5: ("Ground floor", 0), 4.5: ("First floor", 1)}          # name, person on that floor


def pct(v):
    """Whole percent, one decimal below 10% (the plan quotes 7.9% and 2.4%)."""
    return "0%" if v == 0 else (f"{v * 100:.1f}%" if v < 0.1 else f"{v:.0%}")


fused = json.load(open(os.path.join(D, "e10_fused.json")))
sides_path = os.path.join(D, "e10_sides_phys.json")
sides = json.load(open(sides_path)) if os.path.exists(sides_path) else {}
bp = json.load(open(os.path.join(D, "e4_backprojection.json")))     # E4 back-projection, same noise-free echoes


def walls(z, layout):
    """Wall cubes and score for one floor and layout, rescored and checked against the json."""
    if layout == "S+E":
        k = f"z{z}_S+E_intra_phys"; f = os.path.join(D, f"spec2_{k}.npy")
        if not os.path.exists(f):
            return None, None
        pred = SP.walls_runs(np.load(f))[0]
        ref = sides.get(k, dict(missed_frac=0.62, ghost_frac=0.0) if z == 1.5 else None)   # coordinator's value until the json lands
        if ref is None:
            return None, None
    else:
        pred = SP.walls_two(np.load(os.path.join(D, f"sum_z{z}_{layout}_phys.npy")),
                            np.load(os.path.join(D, f"fused_z{z}_{layout}_phys.npy")))
        ref = fused[f"z{z}_{layout}_phys_two_layer"]
    sc = E.score(pred, E.truth(z))
    assert (sc["missed_frac"], sc["ghost_frac"]) == (ref["missed_frac"], ref["ghost_frac"]), (z, layout, sc, ref)
    return pred, sc


INSIDE = ((xc2 > 0.4) & (xc2 < 11.6))[:, None] & ((yc2 > 0.4) & (yc2 < 7.6))[None, :]   # same inset as walls_two


def inner_missed(pred, z):
    """Share of true inner-wall cells (more than 0.4 m inside the outer wall line) with no cube within 30 cm."""
    t = E.truth(z); miss = (distance_transform_edt(~pred) * E.CUBE)[t] > 0.30
    return float(miss[INSIDE[t]].mean())


def missed_fn(pred):
    d = distance_transform_edt(~pred) * E.CUBE if pred.any() else np.full(pred.shape, 99.0)
    def f(x, y):
        i = int(np.clip(np.searchsorted(E.XE2, x) - 1, 0, len(xc2) - 1)); j = int(np.clip(np.searchsorted(E.YE2, y) - 1, 0, len(yc2) - 1))
        return d[i, j] > 0.30
    return f


def floor(ax, z, pred, sides_used, seed, hatch_in=0.025, cube=0.18, row_lw=0.6):
    near = distance_transform_edt(~E.truth(z)) * E.CUBE <= 0.30
    P.plan(ax, z, missed=missed_fn(pred), step=P.step_for(ax, hatch_in), seed=seed)
    for msk, colr in ((pred & near, S.ACCENT), (pred & ~near, S.SOFT)):
        for i, j in zip(*np.nonzero(msk)):
            ax.add_patch(plt.Rectangle((xc2[i] - cube / 2, yc2[j] - cube / 2), cube, cube, fc=colr, ec="none", zorder=5))
    P.trucks(ax, sides=sides_used, lw=row_lw)
    for sd in set(range(4)) - set(sides_used):
        (x0, y0), (x1, y1) = ROWS[sd]
        ax.plot([x0, x1], [y0, y1], c=S.INK, lw=0.5, ls=(0, (2, 2)))


res = {(z, L): walls(z, L) for z in (1.5, 4.5) for L in ("S+N", "S+E", "all4")}
inn = {k: inner_missed(v[0], k[0]) for k, v in res.items() if v[0] is not None}
g, f1 = res[(1.5, "all4")][1], res[(4.5, "all4")][1]

# ---------------- 1. both floors, two trucks moved round all four sides
fig = plt.figure(figsize=(S.COL2, 3.6))
for n, z in enumerate((1.5, 4.5)):
    name, who = FLOOR[z]
    ax = fig.add_axes([0.065 + n * 0.47, 0.12, 0.455, 0.72])
    ax.set_xlim(-3.4, 15.4); ax.set_ylim(-3.4, 11.4); ax.set_aspect("equal")
    pred, s = res[(z, "all4")]
    floor(ax, z, pred, (0, 1, 2, 3), seed=n)
    P.person(ax, B.PEOPLE[who], label=False)
    x0, x1, y0, y1 = B.PEOPLE[who]["box"][:4]                 # label outside the building, leader to the block
    P.lab(ax, B.PEOPLE[who]["name"][:2], (x1, (y0 + y1) / 2) if x0 > 6 else (x0, (y0 + y1) / 2),
          (13.5, (y0 + y1) / 2) if x0 > 6 else (-1.5, (y0 + y1) / 2), ha="center", va="center")
    b = bp[f"z{z}_multi_phys_global"]
    ax.text(0.0, 1.015, f"({'ab'[n]}) {name}, antennas {z} m up\nmissed {pct(s['missed_frac'])} (inner walls "
                        f"{pct(inn[(z, 'all4')])}), ghosts {pct(s['ghost_frac'])}\n"
                        f"back-projection: missed {pct(b['missed_frac'])}, ghosts {pct(b['ghost_frac'])}",
            transform=ax.transAxes, fontsize=9, va="bottom", linespacing=1.3)
    ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8])
    P.ruler(ax, x=True, y=(n == 0), xlabel="East (m)", ylabel="North (m)" if n == 0 else None)
P.title(fig, f"Missed wall: {pct(f1['missed_frac'])} upstairs, {pct(g['missed_frac'])} downstairs; "
             f"ghosts {pct(f1['ghost_frac'])}, {pct(g['ghost_frac'])}",
        "Two trucks moved round all four sides, each on its own clock. Inner walls kept where opposite trucks agree.\n"
        "Red: 20 cm cube on a true wall. Blue: ghost, no wall within 30 cm. Dashed: true wall with no cube within 30 cm.")
P.foot(fig, "Same echoes, 1–3 GHz (401 steps), noise-free, no gain, ground-bounce echoes cut. Simulated (Sionna RT), to scale.")
p1 = S.save(fig, "e10_mirror")

# ---------------- 2. two trucks: three layouts, both floors
LAY = [("S+N", "(a) Parked south\nand north", (0, 2)), ("S+E", "(b) Parked south\nand east", (0, 1)),
       ("all4", "(c) Moved round\nall four sides", (0, 1, 2, 3))]
fig = plt.figure(figsize=(S.COL2, 5.4))
for r, z in enumerate((1.5, 4.5)):
    fig.text(0.012, 0.685 - r * 0.41, f"{FLOOR[z][0]}, {z} m", rotation=90, ha="left", va="center", fontsize=9)
    for n, (L, name, sd) in enumerate(LAY):
        ax = fig.add_axes([0.045 + n * 0.32, 0.53 - r * 0.41, 0.31, 0.31])
        ax.set_xlim(-3.6, 15.6); ax.set_ylim(-3.6, 11.6); ax.set_aspect("equal")
        P.ruler(ax, x=False, y=False)
        if r == 0:
            ax.text(0.5, 1.04, name, transform=ax.transAxes, ha="center", va="bottom", linespacing=1.2)
        pred, s = res[(z, L)]
        if pred is None:
            ax.text(0.5, 0.5, "first floor not run\nfor this layout", transform=ax.transAxes, ha="center", va="center")
            continue
        floor(ax, z, pred, sd, seed=n + 3 * r, hatch_in=0.022, cube=0.2, row_lw=0.8)
        P.person(ax, B.PEOPLE[FLOOR[z][1]], label=False)
        ax.text(0.5, -0.03, f"missed {pct(s['missed_frac'])}, ghosts {pct(s['ghost_frac'])}\n"
                            f"inner walls missed {pct(inn[(z, L)])}", transform=ax.transAxes, ha="center", va="top",
                linespacing=1.25)
sn, al = res[(1.5, "S+N")][1], res[(1.5, "all4")][1]
P.title(fig, f"Parked trucks miss {pct(sn['missed_frac'])} of ground-floor wall; moved round, "
             f"{pct(al['missed_frac'])}",
        "Red: cube on a true wall. Blue: ghost. Dashed: wall missed. Solid rows with dots: where the trucks stand.\n"
        "Inner walls kept where opposite trucks agree; (b) has no opposite pair, so its images are added. Black block: person.")
P.foot(fig, "Simulated (Sionna RT), 1–3 GHz (401 steps), noise-free, no gain, ground-bounce echoes cut, each truck on its own clock.")
p2 = S.save(fig, "two_trucks")

b1 = res[(4.5, "S+E")][1]
with open(os.path.join(S.OUT, "captions_e10.md"), "w") as fh:
    bg, bf = bp["z1.5_multi_phys_global"], bp["z4.5_multi_phys_global"]
    fh.write(f"- e10_mirror.png: Walls imaged as mirrors (E10, final method), two trucks moved round all four sides, each "
             f"truck on its own clock, no gain, ground-bounce echoes cut; inner walls are kept only where the two opposite "
             f"trucks agree. Ground floor: {pct(g['missed_frac'])} of true wall missed, {pct(g['ghost_frac'])} ghosts, wall "
             f"error {g['wall_error_cm']} cm, but {pct(inn[(1.5, 'all4')])} of the inner walls are missed: the cubes found are mostly "
             f"the outer walls. First floor: {pct(f1['missed_frac'])} missed, {pct(f1['ghost_frac'])} ghosts, "
             f"{f1['wall_error_cm']} cm, inner walls {pct(inn[(4.5, 'all4')])} missed. Back-projection on the same echoes (E4): {pct(bg['missed_frac'])} and "
             f"{pct(bf['missed_frac'])} missed, {pct(bg['ghost_frac'])} and {pct(bf['ghost_frac'])} ghosts. Plan 5.1 asks for "
             f"under 5% missed. Simulated, noise-free, flat walls.\n")
    fh.write(f"- two_trucks.png: Two trucks, three ways, both floors. Parked south and north: {pct(res[(1.5, 'S+N')][1]['missed_frac'])} "
             f"(ground) and {pct(res[(4.5, 'S+N')][1]['missed_frac'])} (first floor) of wall missed; they miss the walls "
             f"perpendicular to their sides, because a flat wall reflects back only to antennas in front of it. Parked south "
             f"and east (no opposite pair, so images added, no agreement test): {pct(res[(1.5, 'S+E')][1]['missed_frac'])} "
             f"missed on the ground floor"
             + (f", {pct(b1['missed_frac'])} on the first floor with {pct(b1['ghost_frac'])} ghosts. " if b1 else "; the first-floor run for this layout had not "
                "finished, so (b) is drawn for the ground floor only. ")
             + f"Moved round all four sides (twice the scan time): {pct(g['missed_frac'])} and {pct(f1['missed_frac'])} missed, "
             f"ghosts {pct(g['ghost_frac'])} and {pct(f1['ghost_frac'])}. Walls a layout cannot see count as missed. "
             f"Simulated, noise-free.\n")
print(p1, p2, "S+E first floor:", "yes" if b1 else "not yet")
