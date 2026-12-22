# Held-out villa B, ground floor, top view: pixel detections against the whole-plan search, both over the true walls (simulated).
import os, sys, json; os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.argv = ["x", "B", "nomult"]; import plan_map as PM, villa as V
res = json.load(open("/home/hex/Clew/results/oneside/plan_map_B_nomult.json"))
r = res["ground from chest+mast3"]; plan = r["best_plan"]
xc, w, o = PM.masked_runs("A_bnd_dir_vB", "A_bnd_dir_extpert", None)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "DejaVu Serif"], "font.size": 9})
fig, axs = plt.subplots(1, 2, figsize=(7.16, 3.9), sharey=True)
TRUE, PIX, PLAN = "#9ecae1", "#111111", "#d62728"
def truth(ax):
    for wl in V.WALLS:
        if wl["axis"] == "x" and wl["z"][0] < 1.5 < wl["z"][1]:
            for s0, s1, z0, z1 in V.wall_pieces(wl) + [w5[:4] for w5 in V.windows(wl)]:   # glass counts as facade
                if z0 <= 1.5 <= z1: ax.plot([s0, s1], [wl["at"]] * 2, color=TRUE, lw=7, solid_capstyle="butt", zorder=1)
        if wl["axis"] == "y" and wl["z"][0] < 1.5 < wl["z"][1]:
            for s0, s1, z0, z1 in V.wall_pieces(wl):
                if z0 <= 1.5 <= z1: ax.plot([wl["at"]] * 2, [s0, s1], color=TRUE, lw=7, solid_capstyle="butt", zorder=1)
for ax in axs:
    truth(ax); ax.set_xlim(-0.5, 15.5); ax.set_ylim(-0.6, 12.6); ax.set_aspect("equal")
    ax.set_xlabel("Along the facade, x (m)"); ax.tick_params(direction="in")
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
axs[0].set_ylabel("Depth from the facade, y (m)")
for y, a, b, *_ in w + o:
    axs[0].plot([a, b + PM.O.XBIN * 0.5], [y, y], color=PIX, lw=1.2, zorder=2)
pe, qe = r["pixel_error"]["error"], r["plan_error"]["error"]
axs[0].set_title(f"(a) Detections, chest walk: error {pe:.2f}", fontsize=9)
for y, a, b in [(0.0, 0.0, 15.0), (plan["depth"], 0.0, 15.0)] + [tuple(t) for t in plan["walls"]]:
    axs[1].plot([a, b], [y, y], color=PLAN, lw=2.0, zorder=2)
axs[1].set_title(f"(b) Plan search, chest + mast: error {qe:.2f}", fontsize=9)
axs[1].annotate("true step at x = 8 m;\nsearch put it at 12 m", xy=(12.0, 4.25), xytext=(8.6, 2.0), fontsize=8,
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#111111"))
hs = [plt.Line2D([], [], color=TRUE, lw=7), plt.Line2D([], [], color=PIX, lw=1.2), plt.Line2D([], [], color=PLAN, lw=2.0)]
fig.legend(hs, ["true walls, 1.5 m above the floor", "detected echo (after ghost mask)", "walls of the best plan"],
           loc="lower center", ncol=3, frameon=False, fontsize=8, handlelength=2.2, columnspacing=2.0, bbox_to_anchor=(0.5, 0.0))
fig.subplots_adjust(left=0.07, right=0.99, top=0.93, bottom=0.2, wspace=0.08); out = "/home/hex/Clew/results/figures/plan_search_villaB.png"
fig.savefig(out, dpi=200); print(out)
