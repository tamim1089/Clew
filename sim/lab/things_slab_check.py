"""Beaver: second reading of three of Fox's slab numbers. CALCULATED, straight on, smooth slab, 401 tones 1.6-4.8 GHz, Hann window.
Prints (a) the strongest echo behind 0.25 m and behind 1 m, against the front face, and (b) the closest two equal echoes that still show as two."""
import numpy as np
exec(open(__file__.replace('things_slab_check.py', 'fox_materials.py')).read().split('def mesh')[0])     # Fox's eps() and slab(), not edited
F = np.linspace(1.6e9, 4.8e9, 401); w = np.hanning(401); C = 299792458.0
def profile(spec, r): return np.abs(np.exp(2j * np.pi * np.outer(r, F) * 2 / C) @ (spec * w) / w.sum())

r = np.arange(-0.2, 3.0, 0.005)
for m, d in (('concrete', .2), ('brick', .2), ('plasterboard', .2), ('concrete', .1)):
    p = 20 * np.log10(profile(slab([(eps(m, F), d)], f=F)[0], r) + 1e-12); p -= p[np.abs(r) < .06].max()
    print(f"{m:12s} {d * 100:2.0f} cm slab: strongest behind 0.25 m {p[r >= .25].max():6.1f} dB, behind 1 m {p[r >= 1].max():6.1f} dB")

r = np.arange(-0.2, 0.35, 0.001)
for ph in (0, 90, 180):
    for s in np.arange(0.03, 0.15, 0.001):
        p = profile(1 + np.exp(1j * np.radians(ph)) * np.exp(-4j * np.pi * F * s / C), r)
        top = [i for i in range(1, len(p) - 1) if p[i] > p[i - 1] and p[i] >= p[i + 1] and p[i] > .5 * p.max()]
        if len(top) >= 2: break
    print(f"two equal echoes, phase {ph:3d} deg apart: seen as two from {s * 100:.1f} cm")
