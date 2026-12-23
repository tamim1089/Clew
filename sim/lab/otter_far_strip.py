"""G502 from 20 m: the garden-depth copy on the stored pole scans, first and aimed, three ways of reading it. dB against the face, share of wall-free lanes over -32 dB. Simulated. Truth only picks the lanes.
exact = map value at the garden depth; w12, w15 = strongest value within 0.12 or 0.15 m of it. Wall-free as otter_far_copy.py."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F
S = F.S
for side in ("west", "front"):
    for k in ("", "_aim"):
        f = f"results/neon/raw_hollow_G502_{side}_far20_pole{k}.npz"
        u, v, deep, flip, A0, A, z0, g = S.one(f, "G502", side); gap = float(np.load(f)["dist"]) - 20; W = S.walls_of("G502", side) + S.walls_of("G502", side, True)
        L = [i for i, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - gap) <= .35 for w in W)]
        B = np.where(np.isfinite(A), A, -999.)[L]; out = []
        for name, val in (("exact", np.array([np.interp(gap, v, r) for r in B])), ("w12", B[:, np.abs(v - gap) <= .12].max(1)), ("w15", B[:, np.abs(v - gap) <= .15].max(1))):
            out.append(f"{name}: median {np.median(val):.1f} dB, over -32 in {np.mean(val > -32):.0%}")
        print(f"{side:5s} {os.path.basename(f):42s} garden depth {gap:.2f} m, {len(L) * .1:.1f} m of lanes | " + " | ".join(out), flush=True)
