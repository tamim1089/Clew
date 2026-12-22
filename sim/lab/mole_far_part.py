"""Mole: which part of a shut wood door answers at the pole rows, from 27 m: lintel, leaf or steel frame. Calculated, as mole_far_rows.py (no noise, nothing measured). dB against whole block wall at the same row."""
import numpy as np
exec(open("sim/lab/mole_far_rows.py").read().split('fmt = lambda')[0])
lv = lambda s: db(peak(s) / peak(P.R_IN * col(0, 3.5, h, R)))
steel5 = 0.05 * 2 / (2 * np.sqrt(0.0937 * R / 2))
for h in ROWS:
    lintel = P.R_IN * col(2.1, 3.5, h, R); leaf = P.R_DOOR * col(0, 2.1, h, R); bar = M * col(2.07, 2.12, h, R)
    print(f"row {h} m: lintel alone {lv(lintel):6.1f} | wood leaf alone {lv(leaf):6.1f} | steel top bar 5 cm {lv(bar):6.1f} | shut door (lintel+leaf) {lv(lintel + leaf):6.1f} | open doorway {lv(lintel):6.1f} | whole wall 0.0 dB")
