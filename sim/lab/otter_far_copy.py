"""On the stored G502 far scans: how loud is the map at the garden depth (the face, garden wall, face copy), against places beside it, and at the true walls. Simulated.
Maps as sim/lab/crane_far_score.py (face echo = 0 dB and depth 0). Truth only picks the lanes."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F
S = F.S; P = "/tmp/claude-1000/s/314614984985/scratchpad/pair"
for side in ("west", "front"):
    gap = float(np.load(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz")["dist"]) - 20
    for tag, path in (("pole 2.3+2.8", f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"), ("row 2.3", f"{P}/raw_hollow_G502_{side}_far20_pole_h23.npz"), ("row 2.8", f"{P}/raw_hollow_G502_{side}_far20_pole_h28.npz"), ("drone 4.5+6", f"results/neon/raw_hollow_G502_{side}_far20_drone.npz")):
        if not os.path.exists(path): continue
        u, v, deep, flip, A0, A, z0, g = S.one(path, "G502", side); W = S.walls_of("G502", side) + S.walls_of("G502", side, True)
        def at(z, k): return np.max(A[k][np.abs(v - z) <= .12])
        out = []
        for z in (gap - .5, gap, gap + .5):
            lanes = [k for k, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - z) <= .35 for w in W)]
            val = np.array([at(z, k) for k in lanes]); out.append(f"depth {z:.2f}: median {np.median(val):.1f} dB ({len(lanes) * .1:.1f} m)")
        wl = np.array([at(w["at"] + .15, k) for w in S.walls_of("G502", side) for k, x in enumerate(u) if w["a"] < x < w["b"] and not F.C.near(np.array([x]), w["doors"], 0)[0]])
        print(f"{side:5s} {tag:12s}| " + " | ".join(out) + f" | ground floor inner walls 10/50/90 %: {np.percentile(wl, 10):.0f} / {np.median(wl):.0f} / {np.percentile(wl, 90):.0f} dB", flush=True)
