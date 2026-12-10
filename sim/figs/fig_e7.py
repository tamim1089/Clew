"""E7 as small multiples: the ground-floor plan with only the truck rows used in each case drawn solid
(absent rows thin dashed), and the share of wall missed and of cubes that are ghosts. Data: results/e7/e7.json."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt

res = json.load(open(os.path.join(P.ROOT, "results/e7/e7.json")))
CASES = [("1:S", "South only", (0,)), ("2:S+E", "South + east", (0, 1)), ("2:S+N", "South + north", (0, 2)),
         ("3:S+E+N", "South, east, north", (0, 1, 2)), ("4:all", "All four", (0, 1, 2, 3))]
ROWS = {0: ((-3, -3), (15, -3)), 1: ((15, -2), (15, 10)), 2: ((15, 11), (-3, 11)), 3: ((-3, 10), (-3, -2))}

fig = plt.figure(figsize=(S.COL2, 2.6))
best = min(CASES, key=lambda c: res[f"z1.5_{c[0]}"]["missed_frac"])
for n, (key, name, sides) in enumerate(CASES):
    ax = fig.add_axes([0.005 + n * 0.199, 0.30, 0.19, 0.52])
    ax.set_xlim(-3.6, 15.6); ax.set_ylim(-3.6, 11.6); ax.set_aspect("equal")
    P.plan(ax, 1.5, step=P.step_for(ax, 0.025), seed=n)
    P.trucks(ax, sides=sides, lw=0.8)
    for sd in set(range(4)) - set(sides):
        (x0, y0), (x1, y1) = ROWS[sd]
        ax.plot([x0, x1], [y0, y1], c=S.INK, lw=0.5, ls=(0, (2, 2)))
    P.ruler(ax, x=False, y=False)
    r, r1 = res[f"z1.5_{key}"], res[f"z4.5_{key}"]
    ax.text(0.5, 1.04, f"({'abcde'[n]}) {name}", transform=ax.transAxes, ha="center", va="bottom")
    ax.text(0.5, -0.06, f"missed {r['missed_frac']:.0%}\nghosts {r['ghost_frac']:.0%}", transform=ax.transAxes,
            ha="center", va="top", linespacing=1.3)
rb, ra = res[f"z1.5_{best[0]}"], res["z1.5_4:all"]
P.title(fig, f"Trucks {best[1].lower()} miss {rb['missed_frac']:.0%} of wall; all four miss {ra['missed_frac']:.0%}",
        "Ground floor. Solid rows with dots: trucks used. Dashed: no truck on that side.")
P.foot(fig, "Simulated (Sionna RT), 1–3 GHz (401 steps), same −12 dB rule as E4. A wall cell is missed with no cube within 30 cm.")
p = S.save(fig, "e7_sides")
with open(os.path.join(S.OUT, "captions_e7.md"), "w") as fh:
    g = "; ".join(f"{nm.lower()} {res[f'z1.5_{k}']['missed_frac']:.0%}" for k, nm, _ in CASES)
    f1 = "; ".join(f"{nm.lower()} {res[f'z4.5_{k}']['missed_frac']:.0%}" for k, nm, _ in CASES)
    fh.write(f"- e7_sides.png: Which truck sides are used, drawn on the plan, and the share of wall missed. Ground floor: {g}. "
             f"First floor: {f1}. More sides did not mean fewer missed walls. Simulated.\n")
print(p, best[0])
