"""Two different thin sheets in one plane, field along the joint: which edge form is right? Calculated: 2D moment method (resistive sheets, plane wave from 60 deg, ends faded out over 15 wavelengths) against
 sum  = both rims, each a free rim, added;  one = one rim, weights (Tb - Ta) S + (Ra - Rb) M;  split = the lit side gets only (Ra - Rb) M, the far side only (Tb - Ta) S.
Echo width numbers in dB, |D| sqrt(k). Lit side: 0 to 180 deg."""
import numpy as np
from scipy.special import hankel2
k = 2 * np.pi; N = 1600; L = 40.; h = 2 * L / N; x = (np.arange(N) + .5) * h - L; pp = np.radians(60.); G = k / 4 * h * hankel2(0, k * np.maximum(np.abs(x[:, None] - x[None]), 1e-9)); np.fill_diagonal(G, k / 4 * h * (1 - 2j / np.pi * np.log(1.781072 * k * h / (4 * np.e))))
fade = np.maximum(np.abs(x) - (L - 15), 0) / 15; end = 6 * fade ** 2 / np.maximum(1 - fade, 1e-3)
def mom(ra, rb): J = np.linalg.solve(G + np.diag(np.where(x > 0, ra, rb) + end), np.exp(1j * k * x * np.cos(pp))); return lambda f: k / 4 * h * (J * np.exp(1j * k * x * np.cos(f))).sum() * np.sqrt(2 / np.pi)
R = lambda r: -1 / (1 + 2 * r * np.sin(pp)); S = lambda f, p: 1 / np.cos((f - p) / 2); M = lambda f, p: 1 / np.cos((f + p) / 2); c = 1 / (2 * np.sqrt(2 * np.pi)); db = lambda v: 20 * np.log10(abs(v) + 1e-9)
free = lambda r, f, p: (-R(r)) * S(f, p) + R(r) * M(f, p)
for name, ra, rb in (("metal rim, nothing beside it", 0., 1e6), ("one sheet, cut in two", .3, .3), ("T 0.38 beside T 0.90", .35, 5.), ("T 0.38 beside T 0.70", .35, 1.35), ("metal beside T 0.90", 0., 5.)):
    s = mom(ra, rb); print(name)
    for d in (20, 40, 60, 80, 150, 200, 225, 255, 290, 330):
        f = np.radians(d); g = np.pi - f if d < 180 else 3 * np.pi - f; one = (R(rb) - R(ra)) * S(f, pp) + (R(ra) - R(rb)) * M(f, pp); sp = (R(ra) - R(rb)) * M(f, pp) if d < 180 else (R(rb) - R(ra)) * S(f, pp)
        print(f"  {d:3d} deg: exact {db(s(f)):6.1f} | sum {db(c * (free(ra, f, pp) + free(rb, g, np.pi - pp))):6.1f} | one {db(c * one):6.1f} | split {db(c * sp):6.1f}")
