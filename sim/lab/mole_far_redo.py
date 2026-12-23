"""Mole: the pole-row (2.3, 2.8 m) numbers for the redo list, 27 m. Calculated, flat faces, no noise."""
import numpy as np
exec(open("sim/lab/mole_far_rows.py").read().split('fmt = lambda')[0])
for h in (2.3, 2.8):
    solid = P.R_IN * col(0, 3.5, h, R); z = 0.25 * int(h / 0.25)
    d = lambda **k: dips(h_rows=(h,), **k)[0]
    print(f"row {h}: open door {d():.1f} | shut wood {d(leaf=P.R_DOOR):.1f} | hatch {d(z=(1.0, 1.6)):.1f} | glass half {d(leaf=P.slab(6.3, .02, .008)[0]):.1f} | one steel riser face {z}-{z + .25} m against block wall {db(peak(M * col(z, z + .25, h, R)) / peak(solid)):.1f} dB")
