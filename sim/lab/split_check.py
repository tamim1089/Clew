"""Does H of the ORIGINAL sim/walk.py depend on how many senders are traced together? Same four senders and receivers as hollow_check.py split."""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, walk as K, around as A
K.YAW_DEG = A.YAW["back"]; os.environ["VILLA"] += "_spo"; xml, objs = K.build("A_bnd"); D = A.DIST; K.PANEL_W = 99; dB = lambda a, b: round(float(10 * np.log10((abs(a - b) ** 2).sum() / (abs(b) ** 2).sum() + 1e-30)), 1)
tx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (4., 9.2)])]; rx = [(*p, "p") for p in A.to_house("back", [(x, -D, z) for z in (2., 2.3) for x in (4.02, 9.22)])]
for ray in map(int, sys.argv[1:]):
    R = {}; N = {}
    for n, k in (("1", 1), ("1 again", 1), ("4", 4), ("4 again", 4)): K.TX_PER_TRACE = k; K.PATH_COUNT.clear(); R[n], N[n] = K.run_split(xml, objs, tx, rx, 8, ray)
    print(f"rays {ray:,}: paths {N} | H: 1 against 1 again {dB(R['1 again'], R['1'])}, 4 against 4 again {dB(R['4 again'], R['4'])}, 1 against 4 {dB(R['1'], R['4'])} dB; per sender", [dB(R['1'][:, i], R['4'][:, i]) for i in range(4)], "| most paths wanted", max(p[0] for p in K.PATH_COUNT), flush=True)
