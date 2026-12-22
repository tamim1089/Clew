"""Corner power (abs(HH - VV)^2) along each plan-search wall, over its local noise floor, for villas A and B (simulated).
Data: data/oneside/pauli_{A,B}_polVH_st[_noise].npz and results/oneside/pauli_{A,B}.json (sim/lab/pauli.py)."""
import os, sys, json, shutil, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab"))
import numpy as np
import figstyle as S
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
D = os.path.join(ROOT, "data", "oneside"); R = os.path.join(ROOT, "results", "oneside")


def local_floor(nrow, w):
    return np.array([np.median(nrow[max(0, k - w):k + w + 1]) for k in range(len(nrow))])


fig, axs = plt.subplots(3, 2, figsize=(7.16, 5.4), sharex=True)
letters = iter("abcdef")
for c, v in enumerate("AB"):
    img = np.load(os.path.join(D, f"pauli_{v}_polVH_st.npz")); noi = np.load(os.path.join(D, f"pauli_{v}_polVH_st_noise.npz"))
    res = json.load(open(os.path.join(R, f"pauli_{v}.json")))
    xs, ys = img["xs"], img["ys"]; w = int(round(1.0 / (xs[1] - xs[0])))
    walls = [p for p in res["plan"] if p[0] > 0.5]
    for r in range(3):
        ax = axs[r, c]
        if r >= len(walls):
            ax.set_visible(False); continue
        yw, x0, x1 = walls[r]
        j = np.abs(ys - yw) <= 0.15
        fl = local_floor(noi["dbl"][:, j].max(1), w)
        on = (xs >= x0) & (xs <= x1)
        ax.plot(xs[on], 10 * np.log10(noi["dbl"][on][:, j].max(1) / fl[on]), color=S.SOFT, lw=0.8, label="noise only")
        ax.plot(xs[on], 10 * np.log10(img["dbl"][on][:, j].max(1) / fl[on]), color=S.ACCENT, lw=1.2, label="walk with echoes")
        ax.axhline(res["threshold_db_over_floor"], color=S.BASE, ls="--", lw=0.9, label="threshold from noise")
        for a, s0, s1 in res["truth"]:
            if s0 < yw - 0.3 <= s1 and x0 <= a <= x1:            # a side wall that reaches this wall from the street side
                ax.axvline(a, color=S.WALL, lw=2.0, alpha=1.0, zorder=0)
        for xc, yc, lv in res["corners"]:
            if abs(yc - yw) < 1e-6:
                ax.plot([xc], [lv], "o", color=S.ACCENT, ms=5, mec=S.INK, mew=0.6)
        ax.set_ylim(-15, 20); ax.set_xlim(0, 15)
        if c == 0:
            ax.set_ylabel("dB over noise", fontsize=8)
        ax.set_title(f"villa {v}{' (held out)' if v == 'B' else ''}, wall at y = {yw:g} m", loc="left", fontsize=9)
    if axs[-1, c].get_visible():
        axs[-1, c].set_xlabel("Along the street, x (m)", fontsize=9)
for ax in axs.ravel():                                     # letters in reading order over the visible panels
    if ax.get_visible():
        ax.set_title(f"({next(letters)}) " + ax.get_title(loc="left"), loc="left", fontsize=9)
axs[1, 0].set_xlabel("Along the street, x (m)", fontsize=9)
axs[1, 0].xaxis.set_tick_params(labelbottom=True)
fig.subplots_adjust(top=0.90, bottom=0.12, left=0.09, right=0.98, hspace=0.6, wspace=0.12)
h, l = axs[0, 0].get_legend_handles_labels()
h.append(plt.Line2D([], [], color=S.WALL, lw=2.0)); l.append("true side wall meets this wall")
h.append(plt.Line2D([], [], marker="o", ls="", color=S.ACCENT, mec=S.INK)); l.append("corner found")
pos = axs[2, 0].get_position()
fig.legend(h, l, loc="center", bbox_to_anchor=(pos.x0 + pos.width / 2, pos.y0 + pos.height / 2), ncol=1, fontsize=8, frameon=False)
fig._clew_title = "Only the nearest corner clears the noise in a walking pass"
fig.suptitle(fig._clew_title, x=0.01, ha="left", fontsize=11)
out = S.save(fig, "pauli_corners")
stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
prog = os.path.join(ROOT, "results", "figures", "progress")
n = 1 + max(int(f[:3]) for f in os.listdir(prog) if f[:3].isdigit())
shutil.copy(out, os.path.join(prog, f"{n:03d}_{stamp}_pauli_corners.png"))
print(out)
