"""Table (and with a second argument a picture) of the one-time scores of version 3 and 4. Simulated. Usage: python lines4_table.py <folder with json> [picture.png] [villas...]"""
import sys, json, glob
import numpy as np
F = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]; F = [r for r in F if len(sys.argv) < 4 or r["villa"] in sys.argv[3:]]; print("villa damp dB   v3 tidy shown / wrong m    v4 shown / wrong m    real m")
for r in F: print(f"{r['villa']}   {r['damp']:.1f}        {r['v3_tidy'][0] / r['v3_tidy'][1]:.2f} / {r['v3_tidy'][3]:.1f}             {r['v4'][0] / r['v4'][1]:.2f} / {r['v4'][3]:.1f}          {r['v4'][1]:.1f}")
for k in ("v3", "v3_tidy", "v4"): s = np.array([r[k] for r in F]); print(f"{k:8s} {len(F)} villas: shown {np.mean(s[:, 0] / s[:, 1]):.3f}, lowest {np.min(s[:, 0] / s[:, 1]):.2f}, wrong {s[:, 3].sum():.1f} of {s[:, 2].sum():.1f} m ({s[:, 3].sum() / s[:, 2].sum():.3f}), most in one villa {s[:, 3].max():.1f} m")
if len(sys.argv) > 2:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, tidy as Y, os
    R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 9}); n = len(F); fig, ax = plt.subplots(2, n, figsize=(2.3 * n, 4.4), squeeze=False)
    for i, r in enumerate(F):
        z = np.load(f"{R}/data/err/v4/cache/{r['villa']}.npz"); T = json.loads(str(z["meta"]))["T"]; W3 = Y.tidy({a: Y.runs(z[a + "3"]) for a in "xy"}, r["W"], r["DEPTH"])[0]
        for q, (w, k, name) in enumerate(((W3, "v3_tidy", "version 3"), (r["walls"], "v4", "version 4"))):
            A = ax[q, i]; A.plot([0, r["W"], r["W"], 0, 0], [0, 0, r["DEPTH"], r["DEPTH"], 0], "k", lw=1)
            for a in "xy":
                xy = lambda p, at: (p, at) if a == "x" else (at, p)
                for at, sp in T[a]:
                    for p in sp: A.plot(*xy(p, [at, at]), color="#bbbbbb", lw=6, solid_capstyle="butt", zorder=1)
                for l in w[a]: A.plot(*xy(l[1:3], [l[0]] * 2), color="#c00000", lw=1.6, zorder=2)
            A.set_aspect("equal"); A.set_xticks([0, 5, 10, 15]); A.set_yticks([0, 5, 10]); A.set_title(f"{r['villa']}, {name}\n{r[k][0] / r[k][1]:.2f} shown, {r[k][3]:.1f} m wrong", fontsize=9)
    ax[1, 0].set_xlabel("m along the street"); ax[1, 0].set_ylabel("m from the street wall"); fig.text(.01, .005, "Simulated. Grey: real inner walls. Red: walls drawn from the radar.", fontsize=9); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(sys.argv[2], dpi=150)
