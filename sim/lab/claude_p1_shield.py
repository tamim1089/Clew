"""Does shielding behind the antenna remove the mirrored yard? East side of G502, simulated. Same place 1.83 m from the wall: S1 (65 degree beam, 20 dB shielding) and S2 (20 degree beam, 40 dB), and the contact scan (0.05 m, 40 dB, hood).
Path A leaves and returns through the front of the antenna (house wall, yard wall, house wall): depth g. Path B hits the antenna from behind (house wall, yard wall): depth g minus the distance to the house."""
import os, sys, tempfile; os.environ.update(HARD="1", VILLA="G502", SIDE="east"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, neon_hood_reconstruct as H
from claude_p1_score4 import GAP, NB, dO
P = tempfile.mkdtemp() + "/y.npz"; g, n = GAP["east"], NB["east"]
for t in ("S1_cp_wide", "S2_narrow_cp", "contact"):
    f = "results/neon/raw_hollow_G502_east_hood05_fb40.npz"
    if t != "contact": q = np.load(f"results/neon/standoff_G502_east_{t}.npz"); np.savez(P, H_hollow=q["H_vv"], tx=q["tx"], rx=q["rx"], freqs=q["freqs"], dist=q["dist"]); f = P
    V, x, d, M, a = H.focus_side_fullband(f, "G502", "east"); k = np.flatnonzero((x > 1) & (x < 7) & np.isfinite(M).any(1)); pk = lambda c: np.median([np.nanmax(M[i][np.abs(d - c) <= .12]) for i in k])
    print(f"{t:13s} {a:.2f} m from the wall, dB against the outer wall: path A garden wall {pk(g - dO):.0f}, neighbour {pk(n - dO):.0f} | path B neighbour {pk(n - a - dO):.0f} | inner wall 1.63 m deep {pk(1.63):.0f}")
