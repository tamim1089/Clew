"""What makes the marks 4.0 to 4.6 m behind the upstairs street front? The same few antennas traced with and without the ground (simulated).
Usage: VILLA=G41 HARD=1 ELEMENT=tr38901 FB_DB=20 [NO_GROUND=1] python up4_ground.py <side>   prints, per antenna height, the strongest echoes as depth behind the front wall (one-way path less 1.8 m) and level"""
import sys, os, numpy as np, around as A
import walk as K
V = A.V; side = sys.argv[1]; tag = side + "_gr" + os.environ.get("NO_GROUND", "0"); h = V.HARD_INFO["garden_wall_m"]; W, D = A.W, A.DEPTH
b = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
V.BEHIND += [dict(b, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(b, name="plot_e", axis="y", at=W + 2, a=-1.9, b=D + 2), dict(b, name="plot_b", axis="x", at=D + 2, a=-2.0, b=W + 2)]
v = os.environ["VILLA"]; os.environ["VILLA"] += "_up4_" + tag; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); Z = [z for r in A.ROWS["up"] for z in r]; dep = np.arange(0, 9, 0.02); w = np.hanning(K.NF)
for pair in ((5.5, 5.8), (6.05, 6.3)):
    S = {}
    for x0 in (4.0, 7.0, 10.0):
        t = [(x0 + q, -A.DIST, z) for z in pair for q in (0, .4)]; r = [(x0 + q + .025, -A.DIST, z) for z in pair for q in np.arange(-.4, .8, .1)]
        H, _ = K.run_window(xml, objs, [(*p, "p") for p in A.to_house(side, t)], [(*p, "p") for p in A.to_house(side, r)], 8, 200000)
        for i, q in enumerate(r):
            for j, p in enumerate(t):
                if abs(q[0] - p[0]) <= .45: S.setdefault((p[2], q[2]), []).append(np.abs((H[i, j] * w) @ np.exp(2j * np.pi * np.outer(K.FREQS, 2 * (dep + A.DIST) / 299792458.0))))
    for k, q in sorted(S.items()):
        p = 20 * np.log10(np.sqrt(np.mean(np.square(q), 0)) + 1e-30); p -= p[:50].max(); i = [i for i in range(1, len(p) - 1) if p[i] > p[i - 1] and p[i] >= p[i + 1] and 3 < dep[i] < 6.5]; i = sorted(sorted(i, key=lambda i: -p[i])[:7])
        print("simulated", v, side, "ground", "no " if os.environ.get("NO_GROUND") else "yes", "rows %.2f %.2f" % k, " ".join(f"{dep[j]:.2f}:{p[j]:.0f}" for j in i), flush=True)
