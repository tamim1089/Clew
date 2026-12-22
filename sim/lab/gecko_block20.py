"""Gecko: one-way loss of G502's outer and inner block at 0 and 20 degrees (sideways, upright field). Same solver call as fox_rows_a.py. Calculated."""
import os, sys, numpy as np
os.environ.update(VILLA="G502", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
import hollow as H, block_shape as B
f = np.arange(1.6e9, 4.81e9, 16e6)
for kind in ("out", "in"):
    L, p = H.draw(kind, "G502", 0.0)
    for a in (0.0, 20.0):
        v = np.array([B.layers([(d, [(w, e(q)) for w, e in cc]) for d, cc in L], q, p["period"], a, N=6)[1] for q in f])
        print(f"{kind} {a:.0f} deg: mean one-way loss {-20 * np.log10(np.mean(np.abs(v))):.1f} dB")
