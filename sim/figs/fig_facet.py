"""Facet test figure: Sionna RT plate echo vs plate size, against physical optics.
Data: results/oneside/facet_test.json (measured in simulator); PO from formula."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "/home/hex/Clew/results/"
J = json.load(open(R + "oneside/facet_test.json"))["rows"]
lam = 299792458 / 3.2e9
po = lambda a: 10*np.log10(4*np.pi*a**4/lam**2)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif"],
    "font.size": 8, "text.color": "k", "axes.labelcolor": "k", "xtick.color": "k", "ytick.color": "k",
    "axes.edgecolor": "k", "mathtext.fontset": "stix"})
BLUE, RED, ORG = "#0033cc", "#d00000", "#e07000"
fig, ax = plt.subplots(figsize=(3.5, 2.7))
a = np.logspace(np.log10(0.04), np.log10(1.5), 200)
ax.plot(a, po(a), color=BLUE, lw=1.6)
cols = {3.0: RED, 6.0: ORG}
for d, c in cols.items():
    r = [x for x in J if x["d_m"] == d]
    xs = [x["plate_m"] for x in r]; ys = [x["sionna_dbsm"] for x in r]
    ax.plot([0.04, 1.5], [ys[0], ys[0]], color=c, lw=1.2, ls="--")
    ax.plot(xs, ys, "o", color=c, ms=5, mfc=c, mec="k", mew=0.5, zorder=5)
    ax.text(0.043, ys[0]+0.9, f"Sionna {d:.0f} m: {ys[0]:+.1f}", fontsize=7, ha="left", va="bottom", color="k")
p = [x for x in J if x["plate_m"] == 0.1]
pov = po(0.1)
top = max(x["sionna_dbsm"] for x in p)
for d, xx in [(3.0, 0.1), (6.0, 0.115)]:
    s_ = [x["sionna_dbsm"] for x in p if x["d_m"] == d][0]
    ax.annotate("", xy=(xx, s_), xytext=(xx, pov), arrowprops=dict(arrowstyle="<->", color="k", lw=0.8, shrinkA=0, shrinkB=0))
    ax.text(xx*(0.94 if d == 3.0 else 1.06), 0 if d == 3.0 else 17.5, f"{s_-pov:.1f} dB", ha="right" if d == 3.0 else "left", va="center", fontweight="bold")
ax.set_xscale("log")
ax.set_xlim(0.04, 1.5); ax.set_ylim(-30, 40)
ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1.0]); ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1"])
ax.minorticks_off()
ax.set_xlabel("Plate side (m)"); ax.set_ylabel("Echo (dBsm)")
ax.tick_params(direction="in", length=3)
fig.tight_layout(pad=0.4)
fig.canvas.draw()
xa, xb = 0.06, 0.09
(px0, py0), (px1, py1) = ax.transData.transform([(xa, po(xa)), (xb, po(xb))])
ang = np.degrees(np.arctan2(py1-py0, px1-px0))
xm = 0.048
ax.annotate("physical optics (formula)" if False else "physical optics", xy=(xm, po(xm)), xytext=(0, -3), textcoords="offset points",
            rotation=ang, rotation_mode="anchor", ha="left", va="top", color="k")
for ext in ("png", "svg"):
    fig.savefig(R + f"figures/facet_mirror.{ext}", dpi=300)
fig.savefig(R + "figures/progress/2026-12-14_facet_mirror.png", dpi=300)
print("gaps at 0.1 m:", [(x["d_m"], round(x["sionna_dbsm"]-pov, 1)) for x in p], "PO", [round(po(s), 1) for s in (0.1, 0.3, 1.0)])
