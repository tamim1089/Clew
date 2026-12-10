"""E1 loss as an object: the 20 cm concrete slab, and for each pulse frequency a red bar of the two-way loss
the echo suffers in it, starting at the wall face. Black dashed tick = plan formula. 2 GHz is recomputed here
from the gprMax traces in results/figures/inputs/e1; 1, 3, 4, 5 GHz are read from results/e1/summary.json."""
import os, sys, json
import numpy as np
import h5py
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt
from e1_wall import envelope

res = json.load(open(os.path.join(P.ROOT, "results/e1/summary.json")))["results"]
IN = os.path.join(P.INPUTS, "e1")


def trace(case):
    with h5py.File(os.path.join(IN, f"e1_2GHz_{case}.h5")) as f:
        return np.arange(len(f["rxs/rx1/Ez"])) * f.attrs["dt"], f["rxs/rx1/Ez"][:]


t, w = trace("W"); _, wt = trace("WT"); _, tt = trace("T")
gate = t > 12e-9
loss2 = 20 * np.log10(envelope(np.where(gate, tt, 0)).max() / envelope(np.where(gate, wt - w, 0)).max())
r2 = next(r for r in res if r["fc_GHz"] == 2.0)
assert abs(loss2 - r2["loss_two_way_measured_dB"]) < 0.05, loss2       # traces agree with summary.json

fig = plt.figure(figsize=(S.COL2, 2.9))
ax = fig.add_axes([0.10, 0.20, 0.80, 0.66])
ax.set_xlim(-10, 62); ax.set_ylim(5.6, -0.1)
bb = ax.get_position(); W, H = fig.get_size_inches()
SX = bb.width * W / 72; SY = bb.height * H / 5.7                       # inches per x unit, per row
ax.add_patch(plt.Rectangle((-8, 0.45), 8, 5.1, fc=P.CONCRETE, ec="none", zorder=1))
P.hatch(ax, -8, 0, 0.45, 5.55, slope=SX / SY, sign=-1, step=0.035 / SX * 1.414, z=1.5)   # y axis runs down: sign -1 draws / like the plans
ax.text(-4, 0.25, "20 cm concrete", ha="center", va="bottom")
for k, r in enumerate(res):
    y = k + 1; L = loss2 if r["fc_GHz"] == 2.0 else r["loss_two_way_measured_dB"]
    ax.add_patch(plt.Rectangle((0, y - 0.24), L, 0.48, fc=S.ACCENT, ec="none", zorder=3))
    m = r["loss_two_way_model_dB"]
    ax.plot([m, m], [y - 0.36, y + 0.36], c=S.BASE, ls=(0, (2, 1.5)), lw=1.0, zorder=4)
    ax.text(-8.6, y, f"{r['fc_GHz']:.0f} GHz", ha="right", va="center")
    ax.text(max(L, m) + 1.2, y, f"{L:.1f} dB" + ("  (from the traces)" if r["fc_GHz"] == 2.0 else ""), ha="left", va="center")
ax.set_xticks([0, 10, 20, 30, 40, 50]); ax.set_yticks([])
ax.spines["left"].set_visible(False); ax.spines["bottom"].set_bounds(0, 50)
ax.set_xlabel("Two-way loss of the target echo in the wall (dB)", x=(25 + 10) / 72, ha="center")
P.title(fig, f"The echo loses {res[0]['loss_two_way_measured_dB']:.0f} dB in the wall at 1 GHz and "
        f"{res[-1]['loss_two_way_measured_dB']:.0f} dB at 5 GHz",
        "Red bar: gprMax 2D, pulse in and out through 20 cm concrete. Black dashed tick: plan formula (section 5.2).")
P.foot(fig, "Simulated (gprMax 2D, Ricker pulses). 2 GHz recomputed here from its traces; the other four read from "
       "results/e1/summary.json.")
p = S.save(fig, "e1_wall_loss")
mx = max(abs(r["loss_two_way_measured_dB"] - r["loss_two_way_model_dB"]) for r in res)
with open(os.path.join(S.OUT, "captions_e1.md"), "w") as fh:
    fh.write(f"- e1_scene.png: Radar, 20 cm concrete wall and metal target drawn to scale with the real 2 GHz gprMax echoes on the "
             f"same distance axis: the wall makes the target look 26.3 cm farther (formula 25.8 cm); 26.1 to 26.3 cm at 1 to 5 GHz. Simulated.\n")
    fh.write(f"- e1_wall_loss.png: Two-way loss of the target echo in 20 cm concrete, as a red bar per pulse frequency starting at the "
             f"wall: {', '.join(f'{r['loss_two_way_measured_dB']:.1f}' for r in res)} dB at 1 to 5 GHz, within {mx:.1f} dB of the plan "
             f"5.2 formula (dashed ticks). 2 GHz recomputed from its traces, the rest from summary.json. Simulated (gprMax 2D).\n")
print(p, round(loss2, 2))
