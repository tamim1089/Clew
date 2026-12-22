"""Bee: what standing 10 to 12 m from the garden wall changes against 20 m. Calculated from geometry and spreading only; no trace, no scan read. 3.2 GHz."""
import numpy as np
g, H, lam = 1.82, 1.959, 0.094; L = lambda x: 20 * np.log10(x)
for off in (10.0, 11.5, 20.0):
    R = off + g
    print(f"{off:>4} m: face at {R:.1f} m | echo of wall 5 m in {L((22 + 5) / (R + 5)):+.1f} dB, person 5 m in {2 * L((22 + 5) / (R + 5)):+.1f} dB (against 20 m) | focus width 5 m in, 16 m walk {100 * lam * (R + 5) / 32:.0f} cm")
for fb in (20, 30, 40):
    print(f"front to back {fb} dB: block wall behind the man copies into the house at " + ", ".join(f"{-fb - 8.5 + L(R / (R + b)) + 6:.0f} dB ({b} m behind him)" for R, b in ((13.3, 0.5), (13.3, 1), (13.3, 3))))
