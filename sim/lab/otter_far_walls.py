"""G502 from 20 m: each ground floor inner wall by name, its level on the stored far pole maps against the face echo. Simulated.
Level = loudest within 0.12 m of the wall's drawn depth, per 10 cm lane, doorway lanes left out. Control = same lanes, 1.0 m deeper.
Maps as sim/lab/crane_far_score.py. Truth only picks the lanes."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F
S = F.S
for side in ("west", "front"):
    u, v, deep, flip, A0, A, z0, g = S.one(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz", "G502", side)
    for w in S.walls_of("G502", side):
        lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not F.C.near(np.array([x]), w["doors"], 0)[0]]
        if not lanes: continue
        for tag, z in (("wall", w["at"] + .15), ("1 m deeper", w["at"] + 1.15)):
            if z > v[-1]: continue
            val = np.array([np.max(A[k][np.abs(v - z) <= .12]) for k in lanes])
            print(f"{side:5s} {w['name']:12s} {w['at']:5.2f} m in, {len(lanes) * .1:.1f} m | {tag:10s} median {np.median(val):.0f} dB, over -32 dB in {np.mean(val > -32):.0%}", flush=True)
