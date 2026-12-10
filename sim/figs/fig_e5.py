"""E5: (a) best-so-far fit loss after each accepted move, short fit (60 trials) and long fit (208 trials);
(b) one strip per inner wall, across the wall at true thickness (12 cm brick): true wall in grey, start dashed,
short fit red, long fit blue. Data: results/figures/inputs/e5/e5.json and .../e5/long/e5.json."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt

sh = json.load(open(os.path.join(P.INPUTS, "e5/e5.json")))
lg = json.load(open(os.path.join(P.INPUTS, "e5/long/e5.json")))
walls = sh["walls"]; true = sh["true"]
start = sh["history"][0]["pos"]; end_s = sh["history"][-1]["pos"]; end_l = lg["history"][-1]["pos"]
off = lambda pos, w: round((pos[w] - true[w]) * 100)                     # cm, + = east / north of the true wall
for w in walls:                                                          # the strips show the same numbers as the json
    assert abs(abs(off(end_s, w)) - sh["error_after_cm"][w]) <= 1 and abs(abs(off(end_l, w)) - lg["error_after_cm"][w]) <= 1

fig = plt.figure(figsize=(S.COL2, 3.5))
a = fig.add_axes([0.08, 0.14, 0.33, 0.68])
for d, col, name in ((sh, S.ACCENT, f"short fit, {sh['moves_tested']} trials, {sh['seconds']:.0f} s"),
                     (lg, S.SOFT, f"long fit, {lg['moves_tested']} trials, {lg['seconds']:.0f} s")):
    L = np.minimum.accumulate([h["loss"] for h in d["history"]])
    a.step(np.arange(len(L)), L, where="post", c=col, lw=1.2)
    if d is lg:
        a.text(len(L) - 1 + 0.8, L[-1], "long fit", va="center", ha="left")
    else:
        a.text(3.4, L[3] + 0.0012, "short fit", ha="left", va="bottom")
a.set_xlim(0, 24); a.set_xticks([0, 5, 10, 15, 20]); a.set_ylim(0.088, 0.116)
a.set_yticks([0.09, 0.10, 0.11])
P.ruler(a, x=True, y=True, xlabel="Accepted move", ylabel="Fit loss (best so far)")
a.text(0.0, 1.03, "(a) The loss keeps falling", transform=a.transAxes, va="bottom")

NAME = {"g_y3.5": "wall at y = 3.5 m", "g_y5.0": "wall at y = 5.0 m", "g_x5.0": "wall at x = 5.0 m",
        "g_x4.0": "wall at x = 4.0 m", "g_x6.5": "wall at x = 6.5 m"}
b = fig.add_axes([0.62, 0.14, 0.36, 0.68])
b.set_xlim(-105, 105); b.set_ylim(len(walls) - 0.4, -0.75)
T = 12                                                                   # brick thickness, cm
for k, w in enumerate(walls):
    b.add_patch(plt.Rectangle((-T / 2, k - 0.36), T, 0.72, fc=S.WALL, ec="none", zorder=1))
    for lane, (pos, kw) in enumerate(((start, dict(fc=S.PAPER, ec=S.BASE, ls=(0, (2, 1.2)), lw=0.8)),
                                      (end_s, dict(fc=S.ACCENT, ec="none")), (end_l, dict(fc=S.SOFT, ec="none")))):
        b.add_patch(plt.Rectangle((off(pos, w) - T / 2, k - 0.33 + lane * 0.23), T, 0.20, zorder=3, **kw))
    b.text(-108, k, NAME[w], ha="right", va="center")
b.set_xticks([-100, -50, 0, 50, 100]); b.set_yticks([])
b.spines["left"].set_visible(False)
b.set_xlabel("Offset from the true wall (cm)")
b.text(-105, -0.65, "(b) Where each wall ends up", va="bottom")
P.title(fig, f"Lowest fit loss gave the worst walls: {lg['mean_error_after_cm']:.0f} cm off vs "
             f"{sh['mean_error_before_cm']:.0f} at start",
        f"Grey: true 12 cm brick wall. Black dashed: start (mean {sh['mean_error_before_cm']:.0f} cm off). "
        "Red: short fit (middle lane). Blue: long fit (bottom lane).")
P.foot(fig, "Simulated (Sionna RT). Wall layout given; five ground-floor inner-wall positions fitted to the echoes; "
       "people absent from the model.")
p = S.save(fig, "e5_fit")
with open(os.path.join(S.OUT, "captions_e5.md"), "w") as fh:
    fh.write(f"- e5_fit.png: Fitting the five ground-floor inner-wall positions to the echoes. The loss falls from "
             f"{sh['loss_before']:.4f} to {sh['loss_after']:.4f} in the short fit ({sh['moves_tested']} trials, {sh['seconds']:.0f} s) and "
             f"to {lg['loss_after']:.4f} in the long fit ({lg['moves_tested']} trials, {lg['seconds']:.0f} s), but the mean wall error goes "
             f"from {sh['mean_error_before_cm']:.0f} cm to {sh['mean_error_after_cm']:.0f} cm and {lg['mean_error_after_cm']:.0f} cm; in the long "
             f"fit the wall at x = 5.0 m ends {lg['error_after_cm']['g_x5.0']:.0f} cm off. Each strip shows the wall at true thickness. Simulated.\n")
print(p)
