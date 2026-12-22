"""Floor plans: true inner walls of the ground floor against what rule D draws, for the best, the middle and the worst villa of a set (rank by wall shown).
Simulated. Usage: python sim/figs/fig_hard_rule.py 61 72      -> results/figures/progress/hard_rule_d_G61_G72.png"""
import os, sys, json, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LOOKS = "pole:2.6,boom:2.0,boom:2.55"; TMP = os.path.join(ROOT, "results/oneside/held/looks")
if len(sys.argv) > 1 and sys.argv[1] == "one":
    sys.path[:0] = [ROOT + "/sim", ROOT + "/sim/lab"]; import many_looks as M
    S, O, XC = M.S, M.S.O, M.S.XC; sp = LOOKS.split(","); D = [M.look(ROOT + "/data/pc1", s) for s in sp]; SH = [M.shielded(d, M.YP[s.split(":")[0]]) for d, s in zip(D, sp)]
    d = M.fuse(D, 1, 1.5, 0.2, SH); W = S.facing(M.ZT); ob = O.scene_objects(0.0, 3.5); k = []
    for x, y, z in d[:, :3]:
        a = int(np.clip((x + 1.0) / O.XBIN, 0, len(XC) - 1)); wall = any(a in b and abs(y - q) <= S.TOL_GHOST for _, q, b in W); obj = any(b[0] - .3 <= XC[a] <= b[1] + .3 and b[2] - .25 <= y <= b[3] + .25 and b[4] <= z + .3 and b[5] >= z - .3 for _, b in ob); k.append(0 if wall else 1 if obj else 2)
    side = [(w["at"], w["a"], w["b"]) for w in S.V.WALLS if w.get("axis") == "y" and w["z"][0] < 1]
    json.dump(dict(dots=np.c_[d[:, :2], k].round(3).tolist(), walls=[[float(q), [float(XC[i]) for i in sorted(b)]] for _, q, b in W], side=side), open(f"{TMP}/plan_{os.environ['VILLA']}.json", "w")); sys.exit()
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
a0, a1 = int(sys.argv[1]), int(sys.argv[2]); R = sorted([(lambda r: (r["1.5,s0.2"][0], r["1.5,s0.2"][2], r["villa"]))(json.load(open(f"{TMP}/pole_2.6_boom_2.0_boom_2.55_b3_shield_deep_G{v}.json"))) for v in range(a0, a1 + 1)], reverse=True); n = len(R); pick = [(f"Best of {n}", R[0]), (f"Middle of {n}", R[n // 2]), (f"Worst of {n}", R[-1])]
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 13}); fig, ax = plt.subplots(1, 3, figsize=(15, 6.6), sharey=True)
for A, (name, (shown, false, v)) in zip(ax, pick):
    subprocess.run([sys.executable, "-W", "ignore", __file__, "one"], env=dict(os.environ, VILLA=v, HARD="1", BANDS="3", THIN="deep", OMP_NUM_THREADS="1"), check=True, stderr=subprocess.DEVNULL); P = json.load(open(f"{TMP}/plan_{v}.json")); q = np.array(P["dots"]).reshape(-1, 3)
    for at, a, b in P["side"]: A.plot([at, at], [a, b], color="#9a9a9a", lw=1.6, zorder=1)
    for y, xs in P["walls"]:
        x = np.array(xs)
        for r in np.split(x, np.flatnonzero(np.diff(x) > 0.08) + 1): A.plot([r[0], r[-1]], [y, y], color="black", lw=2.2 if y else 5, zorder=2, solid_capstyle="butt")
    for k, c, m in ((0, "#0057d9", 13), (1, "#e08a00", 9), (2, "#e0102a", 13)):
        s = q[q[:, 2] == k]; A.scatter(s[:, 0], s[:, 1], s=m, color=c, marker="s", linewidths=0, zorder=3 + k)
    for y in (-1.8, -3.0): A.plot([0, 15], [y, y], color="#0a7d32", lw=2.5, zorder=2)
    A.plot([0, 15], [-2.1, -2.1], color="black", lw=2.2, zorder=1); A.text(7.5, -3.75, "two radar passes: over the garden wall, and in the street", ha="center", color="#0a7d32", fontsize=12)
    A.text(7.5, 0.25, "front wall", ha="center", fontsize=12); A.set_title(f"{name}: villa {v}\n" + (f"{100*shown:.0f}% of inner wall shown, {100*false:.0f}% of marks false" if len(q) else "nothing drawn"), fontsize=15); A.set_xlim(-1, 16); A.set_ylim(-4.2, 13.2); A.set_aspect("equal"); A.set_xlabel("along the street (m)")
fig.suptitle("Simulated ground-floor plans: real walls against what the radar rule draws", fontsize=17, y=.985); ax[0].set_ylabel("distance behind the front wall (m)"); H = [plt.Line2D([], [], color=c, lw=w, label=l) for c, w, l in (("black", 2.2, "real wall facing the radar"), ("#9a9a9a", 1.6, "real side wall (not tested here)"), ("#0057d9", 6, "drawn, real wall"), ("#e08a00", 6, "drawn, other real object"), ("#e0102a", 6, "drawn, false"))]
fig.legend(handles=H, loc="lower center", ncol=5, frameon=False, fontsize=13); fig.subplots_adjust(left=.05, right=.99, top=.85, bottom=.17, wspace=.04); out = ROOT + f"/results/figures/progress/hard_rule_d_G{a0}_G{a1}.png"; fig.savefig(out, dpi=110); print(out, pick)
