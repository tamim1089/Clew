"""Calculated: how far an open 2.1 m doorway drops below full wall, for antenna height h, one pass of a flat wall at R metres. Knife-edge (Fresnel) sum over wall height, image path: v = (z - h) sqrt(4 / (lambda R))."""
import numpy as np
from scipy.special import fresnel
def part(a, b):  # integral of exp(-i pi u^2/2) from a to b
    Sa, Ca = fresnel(a); Sb, Cb = fresnel(b); return (Cb - Ca) - 1j * (Sb - Sa)
full = abs(1 - 1j)
for R in (26.0, 40.0):
    for h in (1.35, 2.0, 2.3, 2.77, 3.27, 4.5):
        out = []
        for f in (1.6e9, 3.2e9, 4.8e9):
            lam = 3e8 / f; k = np.sqrt(4 / (lam * R))
            out.append(-20 * np.log10(abs(part((2.1 - h) * k, 50)) / full))
        band = np.mean([abs(part((2.1 - h) * np.sqrt(4 * f / (3e8 * R)), 50)) / full for f in np.linspace(1.6e9, 4.8e9, 401)])
        print(f"R {R:.0f} m, antenna {h:.2f} m: open doorway drop {out[0]:5.1f} / {out[1]:5.1f} / {out[2]:5.1f} dB at 1.6 / 3.2 / 4.8 GHz, whole band about {-20 * np.log10(band):5.1f} dB")
    print(f"   answering zone half height at 3.2 GHz: {np.sqrt(3e8 / 3.2e9 * R / 4) * 1.4:.2f} m (to v = 1.4)")
