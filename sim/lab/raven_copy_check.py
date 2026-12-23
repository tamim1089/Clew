"""Raven: is the garden-wall copy in the pole scan? Level at the garden depth on lanes with no wall there, against the face. Simulated; same quantity Bee reported. Maps by crane_far_score.one."""
import sys, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as K
GAP = dict(west=2.49, front=1.82)
for f in sys.argv[1:]:
    q = K.load(f); g = GAP[q["side"]]; P = K.places(q)
    for d in (1.8, g, 3.0):
        x = [q["Az"][k, np.abs(q["v"] - d) <= .2].max() for k in range(len(q["u"])) if not any(abs(z - d) <= .4 for z in P[k])]; x = np.array([v for v in x if v > -900])
        print(f"{q['side']} {q['kind']}: depth {d} m, {len(x)*.1:.1f} m of wall-free lanes: middle lane {np.median(x):.0f} dB, loudest lane {x.max():.0f} dB, above -34 dB in {100*np.mean(x > -34):.0f} %, above -32 dB in {100*np.mean(x > -32):.0f} %" if len(x) else f"{q['side']} {q['kind']}: depth {d} m: no wall-free lane")
