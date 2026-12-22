"""Raven: lowest second height (after 2.8 m) that tells a ground wall (0 to 3 m) from an upstairs wall (3.5 to 6.5 m) at 22 to 37 m. Calculated (Fresnel strip as raven_floors.py), antennas one at a time.
Two models. MIRROR: the upright wall alone. CORNERS: plus the right angle of wall with floor (seen from above that floor) and wall with ceiling (seen from below it), reflection of concrete eps 5,
vertical polarisation at that grazing angle, counted when its extra range is under 0.25 m (else it lands outside the rule's depth window)."""
import numpy as np
lam = .0937
def inte(h, z1, z2, R, zc):
    z = np.arange(z1, z2, .002); v = (z - zc) * np.sqrt(4 / (lam * R)); return np.sum(np.exp(-.5j * np.pi * v ** 2)) * (v[1] - v[0]) / (1 - 1j)
def gam(psi, e=5.): s = np.sin(psi); q = np.sqrt(e - np.cos(psi) ** 2); return (e * s - q) / (e * s + q)
def level(h, z1, z2, R, corners):
    a = inte(h, z1, z2, R, h)
    if corners:
        for zc, has in ((z1, h > z1), (z2, h < z2)):
            extra = np.hypot(R, h - zc) - R
            if has and extra < .25: a += 2 * gam(np.arctan(abs(h - zc) / R)) * inte(h, z1, z2, R, zc) * np.exp(-4j * np.pi * extra / lam)
    return 20 * np.log10(abs(a) + 1e-9)
Rs = np.arange(22.5, 37.01, .25)
for corners in (False, True):
    base = np.array([(level(2.8, 0, 3, R, corners), level(2.8, 3.5, 6.5, R, corners)) for R in Rs]); got = {}; print("CORNERS" if corners else "MIRROR")
    for h in np.round(np.arange(3.0, 6.01, .1), 1):
        q = np.array([(level(h, 0, 3, R, corners), level(h, 3.5, 6.5, R, corners)) for R in Rs]) - base; sep = q[:, 1] - q[:, 0]
        if h in (3.5, 3.8, 4.0, 4.2, 4.5, 6.0): print(f"  second height {h}: ground changes {q[:,0].min():+.0f} to {q[:,0].max():+.0f} dB, upstairs {q[:,1].min():+.0f} to {q[:,1].max():+.0f}, separation {sep.min():.0f} to {sep.max():.0f}; ranges with under 6 dB separation {100*np.mean(sep<6):.0f} %")
        if sep.min() >= 6: got.setdefault("separation", h)
        if (q[:, 0] <= -6).all() and (q[:, 1] >= 6).all(): got.setdefault("rule", h)
    print(f"  lowest height with 6 dB separation at every range: {got.get('separation')} m; with each wall changing by 6 dB the right way (the frozen rule): {got.get('rule')} m")
