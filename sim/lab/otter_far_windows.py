"""G502 from 20 m: is the garden depth line (the copy) louder or weaker in front of the coated ground floor windows than beside them? Stored far pole maps, dB against the face. Simulated."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F, villa as V  # also prints all lanes, as otter_far_copy.py
S = F.S
for side, name in (("west", "west"), ("front", "facade")):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"
    u, v, deep, flip, A0, A, z0, g = S.one(f, "G502", side); gap = float(np.load(f)["dist"]) - 20
    o = next(w for w in V.WALLS if w["name"] == name); inside = lambda x, L: any(p[0] < x < p[1] for p in L)
    win = [(p[0], p[1]) for p in o["windows"] if p[2] < 3]
    for tag, lanes in (("windows", [k for k, x in enumerate(u) if inside(x, win)]), ("blank wall", [k for k, x in enumerate(u) if not inside(x, win) and not inside(x, o["doors"])]), ("all lanes", list(range(len(u))))):
        val = np.array([np.max(A[k][np.abs(v - gap) <= .12]) for k in lanes])
        print(f"{side:5s} {tag:10s} {len(lanes) * .1:4.1f} m: garden depth {gap:.2f} m, quartiles {np.percentile(val, 25):.1f} / {np.median(val):.1f} / {np.percentile(val, 75):.1f} dB, over -32 dB in {np.mean(val > -32):.0%}", flush=True)
