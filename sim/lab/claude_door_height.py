"""How much weaker is an open doorway than the wall beside it, seen from 20 m, for each antenna height? Calculated, no scan, no villa.
A flat wall strip from z1 to z2 at distance R answers an antenna at height h with the sum over z of exp(-2jk (z-h)^2 / (2R)) (both ways, Fresnel). Along the walk the picture is sharp (about 0.3 m), so the lane in the middle of the doorway
sees only the strip above the door. Whole 1.6 to 4.8 GHz band, added in phase as the picture does. Ground floor wall 0 to 2.96 m, door top 2.1 m. Upstairs wall 3.5 to 6.46 m, door top 5.6 m. Slab and beams left out.
  python sim/lab/claude_door_height.py"""
import numpy as np
c = .299792458; F = np.linspace(1.6, 4.8, 81); W = np.hanning(81)
def strip(z1, z2, h, R):
    z = np.arange(z1, z2, .01) + .005; ex = np.sqrt(R ** 2 + (z - h) ** 2) - R                       # one way extra path
    d = np.arange(-.1, .5, .01); g = np.exp(-4j * np.pi * np.outer(F, ex) / c).sum(1) * .01 * np.sqrt(F / F.mean())      # per tone, wall strip answer
    return np.abs((g * W) @ np.exp(4j * np.pi * np.outer(F, d) / c)).max() / W.sum()                  # best depth cell near the wall
db = lambda a, b: 20 * np.log10(a / b)
for name, lo, top, hi, H in (("ground floor", 0., 2.1, 2.96, (.8, 1.2, 1.5, 1.8, 2.1, 2.3, 2.8, 3.3, 4.3, 5.5, 7.)), ("upstairs", 3.5, 5.6, 6.46, (2.8, 3.3, 3.8, 4.3, 4.8, 5.3, 5.9, 6.2, 6.6, 7.2))):
    for R in (29., 36.):
        ref = max(strip(lo, hi, h, R) for h in np.arange(lo, hi, .1)); print(f"{name}, wall {R:.0f} m away, one height. Doorway against wall, and the wall against its own best height:")
        print("   " + " | ".join(f"{h} m: {db(strip(top, hi, h, R), strip(lo, hi, h, R)):+.0f} dB ({db(strip(lo, hi, h, R), ref):+.0f})" for h in H), flush=True)
