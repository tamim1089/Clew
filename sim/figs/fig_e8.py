"""E8: share of wall missed when the four trucks are imaged together (coherent, cross-truck pairs) with random
clock offsets between trucks, two random draws per offset, against each truck imaged alone and the magnitudes
added (incoherent, immune to clock offsets). Data: results/figures/inputs/e4/e8.json (sim/e4_image.e8)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import figstyle as S
import paper as P
import matplotlib.pyplot as plt

res = json.load(open(os.path.join(P.INPUTS, "e4/e8.json")))
SIG = [0, 10, 30, 100, 300, 1000]
C_CM_PS = 0.0299792458                                                  # light travels 0.03 cm per ps
inc = res["incoherent_per_truck"]["missed_frac"] * 100
coh = {s: np.array(res[f"coherent_{s}ps"]["missed_frac"]) * 100 for s in SIG}

fig = plt.figure(figsize=(S.COL2, 2.9))
ax = fig.add_axes([0.09, 0.22, 0.62, 0.62])
x = np.arange(len(SIG))
ax.plot([-0.4, len(SIG) - 0.6], [inc, inc], c=S.ACCENT, lw=1.2)
ax.text(len(SIG) - 0.5, inc, f"each truck alone,\nmagnitudes added: {inc:.0f}%", va="center", ha="left")
for i, s in enumerate(SIG):
    ax.plot([i - 0.08, i + 0.08], coh[s], "o", c=S.SOFT, ms=4.5, ls="none")
ax.text(len(SIG) - 0.5, coh[SIG[-1]].mean() + 12, "all trucks together\n(one dot per random draw)", va="center", ha="left")
ax.set_xlim(-0.5, len(SIG) - 0.5); ax.set_ylim(40, 95)
ax.set_xticks(x); ax.set_xticklabels([f"{s} ps\n{s * C_CM_PS:.1f} cm".replace(".0 cm", " cm") for s in SIG])
ax.set_yticks([40, 50, 60, 70, 80, 90])
P.ruler(ax, x=True, y=True, xlabel="Clock offset between trucks, rms (time, and the distance light covers in it)",
        ylabel="Wall missed (%)")
c0 = coh[0].mean()
P.title(fig, f"All trucks imaged together miss {c0:.0f}% of wall; each alone, {inc:.0f}%",
        "Even with perfect clocks (0 ps) the joint image misses more. Above 100 ps the result depends on the random draw.")
P.foot(fig, "Ground floor, simulated (Sionna RT), 1–3 GHz (401 steps), −12 dB rule. Two random clock draws per offset.")
p = S.save(fig, "e8_clock")
with open(os.path.join(S.OUT, "captions_e8.md"), "w") as fh:
    fh.write(f"- e8_clock.png: Share of ground-floor wall missed when all four trucks are imaged together with random clock offsets "
             f"between trucks (two draws each): {', '.join(f'{s} ps ' + '/'.join(f'{v:.0f}' for v in coh[s]) for s in SIG)} %. "
             f"Imaging each truck alone and adding magnitudes, which no clock offset affects, misses {inc:.0f}%. Simulated.\n")
print(p)
