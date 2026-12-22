"""First wall score, 2026-12-22 14:09: ground floor of the best, second and worst of the four villas (two villas got nothing), real plan on the left, what the frozen rule drew on the right. Simulated. Main version only: cleaned, no band inputs, pass 2, aim 0.05.
Usage: python sim/figs/fig_score_walls.py"""
import os, sys, json, subprocess
J = "data/err/v8_score/score_clean1_band0.json"; K = "pass 2 0.05"; OUT = "results/figures/progress/walls_first_score_2026-12-22"
if len(sys.argv) > 1:
    import villa as V
    print("@" + json.dumps(dict(D=V.OUT["depth"], w=[dict(ax=w["axis"], at=w["at"], a=w["a"], b=w["b"], out=w["grp"] == "out", d=[list(x[:2]) for x in w["doors"]], win=[list(x[:2]) for x in w["windows"] if x[2] < 2.2]) for w in V.WALLS if w["grp"] != "bnd" and w["z"][0] <= 1.5 < w["z"][1]]))); sys.exit()
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 12})
R = json.load(open(J))[K]; order = sorted(R, key=lambda v: (-R[v][1] / R[v][2], R[v][2])); pick = [("Best", order[0]), ("Second", order[1]), ("Worst", order[-1])]; fig, ax = plt.subplots(3, 2, figsize=(9.2, 11.4)); INK, GOOD, BAD = "#111111", "#0b6e3b", "#c8102e"
def cut(a, b, gaps):
    p = a; out = []
    for x, y in sorted(gaps): out.append((p, x)); p = y
    return [q for q in out + [(p, b)] if q[1] > q[0]]
for i, (n, v) in enumerate(pick):
    r = subprocess.run([sys.executable, "-W", "ignore", __file__, v], capture_output=True, text=True, env=dict(os.environ, VILLA=v, HARD="1", SIDE="back", PYTHONPATH="sim:sim/lab")).stdout; H = json.loads(r[r.index("@") + 1:]); D = H["D"]
    for k in (0, 1):
        x = ax[i, k]; x.set_aspect("equal"); x.set_xlim(-.6, 15.6); x.set_ylim(-.6, D + .6); x.set_xticks(range(0, 16, 5)); x.set_yticks(range(0, int(D) + 1, 5)); x.tick_params(length=3); [s.set_visible(False) for s in x.spines.values()]
        line = lambda ax_, at, p, q, **o: x.plot([p, q], [at, at], **o) if ax_ == "x" else x.plot([at, at], [p, q], **o)
        for w in H["w"]:
            if w["out"]: [line(w["ax"], w["at"], p, q, color=INK, lw=4, solid_capstyle="butt") for p, q in cut(w["a"], w["b"], w["d"] + w["win"])]; [line(w["ax"], w["at"], p, q, color="#2a6fbb", lw=1.6) for p, q in w["win"]]
            elif k == 0: [line(w["ax"], w["at"], p, q, color=INK, lw=2.2, solid_capstyle="butt") for p, q in cut(w["a"], w["b"], w["d"])]
        if k: 
            for a in "xy":
                for t, p, q in [z[:3] for z in R[v][-1][a]]:
                    g = np.arange(p, q, .05) + .025; ok = np.array([any(w["ax"] == a and not w["out"] and abs(w["at"] - t) <= .3 and w["a"] - .3 <= s <= w["b"] + .3 for w in H["w"]) for s in g])
                    for c, m in ((GOOD, ok), (BAD, ~ok)):
                        for s in g[m]: line(a, t, s - .026, s + .026, color=c, lw=3.4, solid_capstyle="butt")
            if not (R[v][-1]["x"] or R[v][-1]["y"]): x.text(7.5, D / 2, "The rule drew nothing here", ha="center", va="center", fontsize=13)
        x.set_title((f"{n} of four villas: the real ground floor" if n != "Worst" else "Worst, one of two like this: the real ground floor") if k == 0 else f"Found: {100 * R[v][1] / R[v][2]:.0f} % of {R[v][2]:.0f} m inner wall, {R[v][4]:.1f} m drawn wrong", fontsize=12.5, loc="left")
        if i == 2: x.set_xlabel("m along the front")
        if k == 0: x.set_ylabel("m from the front")
fig.text(.075, .012, "Green: a wall stands there (within 0.3 m). Red: no wall stands there. Blue: windows. Doorways count as wall.\nThe outer walls are given, the radar did not find them. Simulated: dry walls, no clutter, the radar's own echo left out.", fontsize=11, ha="left", va="bottom"); fig.tight_layout(rect=(0, .05, 1, 1)); os.makedirs(os.path.dirname(OUT), exist_ok=True); fig.savefig(OUT + ".png", dpi=130); print(OUT + ".png")
