# Lynx: breathing seen across the house (forward) against breathing seen from the same side. Calculated, textbook formulas.
import numpy as np
lam, dchest = 3e8/3e9, 0.004
for d, h in ((6, 0.0), (6, 0.5), (6, 1.0), (6, 3.0), (6, 6.0)):   # person midway, d to each antenna, h off the line
    beta = 180 - 2*np.degrees(np.arctan2(h, d))
    s = abs(np.cos(np.radians(beta/2)))
    ex = 2*np.hypot(d, h) - 2*d
    print(f"{h:3.1f} m off the line: bistatic angle {beta:5.1f} deg, phase swing against same-side {20*np.log10(s) if s>1e-9 else -np.inf:6.1f} dB, arrives {ex/3e8*1e9:5.2f} ns after the direct signal")
A, width = 1.7*0.25, 0.25                                       # lying person seen level from the side
sf = 4*np.pi*A*A/lam**2; sb = 0.5
print(f"forward cross-section {sf:.0f} m2 (still shadow) = {10*np.log10(sf/sb):+.0f} dB over 0.5 m2 back echo")
print(f"breathing part: forward {10*np.log10(sf*(dchest/width)**2):.1f} dBsm, back {10*np.log10(sb*(4*np.pi*dchest/lam)**2):.1f} dBsm")
