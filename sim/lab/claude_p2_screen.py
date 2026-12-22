"""P2 idea, calculated only: an absorbing screen carried behind the antennas, no contact with the house. The yard path antenna, house wall, yard wall, house wall, antenna crosses the antenna's own place twice, so the screen shades it twice.
Fresnel diffraction round two opaque square screens on the unfolded path, 1.6 to 4.8 GHz, then focused in depth like the radar does. Remainder = strongest level at any depth, because waves round a big screen arrive later and look deeper. Paraxial, so wide screens are approximate. Left out: ground, the screen's own echo, side offsets, ends of the walls."""
import numpy as np
from scipy.special import fresnel
C0 = 299792458.; F = np.linspace(1.6e9, 4.8e9, 161); win = np.hanning(len(F) + 2)[1:-1]
def one(h, D, lam):
    S, C = fresnel(h * np.sqrt(2 / (lam * D))); return (C + 1j * S) * 2 / (1 + 1j)
def twos(h, d1, d2, d3):
    """Both screens block, one axis, all tones. Phase matrix stepped from tone to tone."""
    K = 2 * np.pi * F / C0; n = int(90 + .7 * K[-1] * h * h * (.5 / d1 + 2. / d2 + .5 / d3)); u, w = np.polynomial.legendre.leggauss(min(n, 900)); u, w = u * h, w * h
    P = .5 * (u[:, None] ** 2 / d1 + (u[:, None] - u[None]) ** 2 / d2 + u[None] ** 2 / d3); Q = np.exp(1j * K[0] * P); st = np.exp(1j * (K[1] - K[0]) * P); a, b, c = 1 / d1 + 1 / d2, 1 / d2, 1 / d2 + 1 / d3; out = []
    for k in K: out.append(w @ Q @ w / (2 * np.pi * 1j / k / np.sqrt(a * c - b * b))); Q *= st
    return np.array(out)
def rest(W, a, g):
    """Remainder of the yard path against no screen: strongest level at any depth, and where."""
    d1, d2, d3 = 2 * a, 2 * (g - a), 2 * a; D1, D2 = 1 / (1 / d1 + 1 / (d2 + d3)), 1 / (1 / (d1 + d2) + 1 / d3); lam = C0 / F
    T = 1 - one(W / 2, D1, lam) ** 2 - one(W / 2, D2, lam) ** 2 + twos(W / 2, d1, d2, d3) ** 2
    z = np.arange(-.2, 5., .01); p = 20 * np.log10(np.abs((T * win)[None] * np.exp(-4j * np.pi * F[None] * z[:, None] / C0) @ np.ones(len(F))) / win.sum()); m = p.argmax(); assert 0 < m < len(z) - 1, 'peak on the edge of the search'; return p[m], z[m]
assert abs(rest(1e-3, 1.8, 4.)[0]) < .1, "no screen must change nothing"
v = 1.5 * np.sqrt(2 / (.094 * 2.)); assert abs(abs(1 - one(1.5, 2., .094)) / (2 * .2251 / v) - 1) < .15 or abs(1 - one(1.5, 2., .094)) < 2.4 * .2251 / v, "one strip must match two textbook knife edges"
import sys
for nm, g in (("garden wall 2.08 m", 2.08), ("neighbour 4.15 m", 4.15)):
    if sys.argv[1:] and not nm.startswith(sys.argv[1]): continue
    for a in (1., 1.83):
        print(f"{nm}, antennas {a:.2f} m from the house, screen size: remainder at depth behind the mirrored wall | " + "  ".join("{:.1f} m: {:.0f} dB at +{:.2f} m".format(W, *rest(W, a, g)) for W in (.8, 1.2, 1.6, 2., 3.)), flush=True)
