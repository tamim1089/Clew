"""People layer: where the breathing difference image puts its peak, against where each person stands,
on the plan of their floor. Data: results/figures/inputs/e4/people.json (from sim/e4_image.people: two snapshots
5 mm of chest motion apart, differenced and back-projected; noise-free and 40 dB below the building echo)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import building as B
import matplotlib.pyplot as plt

res = json.load(open(os.path.join(P.INPUTS, "e4/people.json")))
fig = plt.figure(figsize=(S.COL2, 3.0))
out = []
for n, (z, name) in enumerate(((1.5, "(a) Ground floor, person P1"), (4.5, "(b) First floor, person P2"))):
    ax = fig.add_axes([0.065 + n * 0.49, 0.14, 0.44, 0.70])
    ax.set_xlim(-0.8, 13.6); ax.set_ylim(-0.8, 9.5); ax.set_aspect("equal")
    P.plan(ax, z, step=P.step_for(ax, 0.025), seed=n)
    p = [q for q in B.PEOPLE if q["box"][4] <= z <= q["box"][5]][0]
    P.person(ax, p, side="below")
    r0, r40 = res[f"z{z}_snrNone"], res[f"z{z}_snr40.0"]
    tx, ty = r0["true_xy"]
    for r, col, mk in ((r40, S.SOFT, "+"), (r0, S.ACCENT, "x")):
        fx, fy = r["found_xy"]
        ax.plot([tx, fx], [ty, fy], c=col, lw=0.7, zorder=6)
        ax.plot(fx, fy, mk, c=col, ms=6, mew=1.3, zorder=7)
    fx, fy = r0["found_xy"]
    ax.text(0.0, 1.04, f"{name}\npeak {r0['error_m']:.2f} m away (with noise {r40['error_m']:.2f} m)", transform=ax.transAxes,
            va="bottom", linespacing=1.3)
    out.append(r0["error_m"])
    ax.set_xticks([0, 4, 8, 12]); ax.set_yticks([0, 4, 8])
    P.ruler(ax, x=True, y=(n == 0), xlabel="East (m)", ylabel="North (m)" if n == 0 else None)
    if z == 1.5:
        P.lab(ax, "peak outside the east wall", (fx, fy + 0.3), (13.5, 9.0), ha="right", va="center")
P.title(fig, f"The breathing peak lands {out[0]:.2f} m and {out[1]:.2f} m from the people",
        "Black block: the person, true size. Red ×: strongest point, noise-free. Blue +: with noise 40 dB below the building echo.")
P.foot(fig, "Simulated (Sionna RT, 1–3 GHz). Two snapshots 5 mm of chest motion apart, differenced and back-projected.\n"
       "A person counts as found when the peak is within 0.5 m: neither is.")
pth = S.save(fig, "people_layer")
with open(os.path.join(S.OUT, "captions_people.md"), "w") as fh:
    g, f = res["z1.5_snrNone"], res["z4.5_snrNone"]
    fh.write(f"- people_layer.png: Where the breathing difference image peaks, on the plan. Ground floor: {g['error_m']} m from P1, just "
             f"outside the east wall at {g['found_xy']}; with noise 40 dB below the building echo {res['z1.5_snr40.0']['error_m']} m. "
             f"First floor: {f['error_m']} m from P2 (also {res['z4.5_snr40.0']['error_m']} m with noise). Neither counts as found "
             f"(0.5 m rule). Peak-to-median {g['peak_to_median_dB']} and {f['peak_to_median_dB']} dB. Simulated.\n")
print(pth)
