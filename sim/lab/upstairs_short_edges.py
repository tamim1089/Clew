"""Claude's short-edge factor min(1, L/w), checked without his code (Hawk, 23 Dec).
Physical optics: direct sum over a flat plate with exact distances, one antenna 22.5 m from the end edge, seen past that end.
Small faces: plain Fresnel integrals (exact product for a rectangle). All numbers calculated, nothing measured."""
import numpy as np
from scipy.special import fresnel
C0, FC, R = 299792458.0, 3.2e9, 22.5
F = np.arange(1.6e9, 4.8001e9, 0.1e9); K = 2 * np.pi * F / C0; H = 0.006

def width(f):                                   # w for one antenna at R, path square to the edge
    return np.sqrt(C0 / f * R / 2)

def po(L, theta, y0, endless=False, depth=2.0):
    """plate z=0, x 0..depth (far half faded out), edge along y; antenna at (-R sin, y0, R cos): its mirror point is past x=0"""
    x = np.arange(H / 2, depth, H); wx = np.where(x < depth / 2, 1.0, np.cos(np.pi * (x - depth / 2) / depth) ** 2) * H
    if endless:
        W = 10.0; y = y0 + np.arange(-W, W, H) + H / 2; u = np.abs(y - y0); wy = np.where(u < W / 2, 1.0, np.cos(np.pi * (u - W / 2) / W) ** 2) * H
    else:
        n = max(int(np.ceil(L / H)), 10); y = -L / 2 + (np.arange(n) + .5) * L / n; wy = np.full(n, L / n)
    ax, az = -R * np.sin(theta), R * np.cos(theta); out = np.zeros(len(F), complex)
    for i in range(0, len(x), 40):
        r2 = (x[i:i + 40, None] - ax) ** 2 + (y[None] - y0) ** 2 + az ** 2; r = np.sqrt(r2)
        amp = (wx[i:i + 40, None] * wy[None] * az / (r * r2)).ravel(); r = r.ravel()
        step = np.exp(-2j * (K[1] - K[0]) * r); ph = np.exp(-2j * K[0] * r)      # tone by tone without a new exp per tone
        for k in range(len(F)):
            out[k] += amp @ ph; ph *= step
    return 1j * F / C0 * out

def peak(U):                                    # loudest point of the range profile near the end edge
    d = np.linspace(-.25, .25, 251); win = np.blackman(len(F) + 2)[1:-1]
    return np.abs(np.exp(2j * np.outer(R + d, K)) @ (win * U)).max()

def ends(f, L, y0):                             # finite edge / endless edge, from the two end distances (complex)
    w = width(f); a, b = -L / 2 - y0, L / 2 - y0
    Sa, Ca = fresnel(np.sqrt(2) * a / w); Sb, Cb = fresnel(np.sqrt(2) * b / w)
    return ((Cb - Ca) - 1j * (Sb - Sa)) / (1 - 1j)

dB = lambda v: 20 * np.log10(np.abs(v) + 1e-12)
endless = {t: po(0, np.radians(t), 0.0, endless=True) for t in (17, 40)}
print('(1) strip 6 cm x 2 m seen past its end. dB against the endless edge; "off" = factor minus physical optics')
for t, E in endless.items():
    S = po(.06, np.radians(t), 0.0)
    r = dB(S / E); own = dB(np.minimum(1, .06 / width(F))); atfc = dB(.06 / width(FC))
    print(f'  {t} deg off the plate normal: ' + ', '.join(f'{F[k]/1e9:.1f} GHz PO {r[k]:.1f} (L/w {own[k]:.1f})' for k in (0, 8, 16, 24, 32)))
    print(f'     worst tone, factor taken per tone: {np.abs(own - r).max():.1f} dB off; one factor at 3.2 GHz: {np.abs(atfc - r).max():.1f} dB off')
    print(f'     range-profile peak: PO {dB(peak(S) / peak(E)):.1f} dB; endless x L/w at 3.2 GHz {atfc:.1f} dB, off {atfc - dB(peak(S) / peak(E)):+.1f} dB')
print('(2) 40 deg, range-profile peak, dB against the endless edge; the edge point is where Claude\'s path touches the edge')
for name, L in (('door head 0.9 m', .9), ('cabinet 0.5 m', .5), ('wall end 2.5 m', 2.5)):
    for where, y0 in (('mid-edge', 0.0), ('quarter from an end', L / 4), ('at an end', L / 2), ('25 cm past the end', L / 2 + .25)):
        S = po(L, np.radians(40), y0); E = endless[40]; truth = dB(peak(S) / peak(E))
        fac = dB(min(1, L / width(FC))); fr = dB(peak(ends(F, L, y0) * E) / peak(E))
        got = f'L/w {fac:5.1f} (off {fac - truth:+.1f})' if where != '25 cm past the end' else 'tracer gives no path at all'
        print(f'  {name:16s} {where:20s} PO {truth:6.1f} | {got:28s} | two-ends Fresnel {fr:6.1f} (off {fr - truth:+.1f})')
print('(3) mirror point ON a small square face, 3.2 GHz, error against the exact rectangle, dB (tracer adds mirror + edges)')
w = width(FC)
for a in (.25, .5, 1.0):
    for where, x0 in (('centre', 0.0), ('near a corner', .4 * a)):
        Fx = ends(FC, a, x0); Dx = Fx - 1; s = min(1, a / w)
        truth = Fx * Fx; asis = 1 + 2 * Dx; edges = 1 + 2 * Dx * s; both = s * s
        print(f'  {a:4.2f} m face, {where:13s}: true {dB(truth):6.1f} dB under a big wall | tracer as is {dB(asis)-dB(truth):+6.1f} | edges scaled {dB(edges)-dB(truth):+6.1f} | mirror x (a/w)(b/w), its edges dropped {dB(both)-dB(truth):+5.1f}')
P, tx_im, rx = np.array([5.53, -1.8075, 1.939]), np.array([-22.49, -10.34, 2.3]), np.array([-22.49, 6.725, 2.3])
s1, s2 = np.linalg.norm(P - tx_im), np.linalg.norm(rx - P); sinb = np.sqrt(1 - ((P - tx_im)[1] / s1) ** 2); wg = np.sqrt(C0 / FC * s1 * s2 / (s1 + s2)) / sinb
print(f'gate corner: s1 {s1:.1f} m, s2 {s2:.1f} m, sin beta {sinb:.3f}, w {wg:.2f} m, factor {dB(.06 / wg):.1f} dB')
print('(3b) every mirror-point position on and around a face (2 cm grid): where does scaling only the edges do worse than leaving them?')
for a, b in ((.06, 2.0), (.25, .25), (.5, .5), (.5, 2.0), (.9, 2.1), (1.5, 1.5)):
    X, Y = np.meshgrid(np.arange(-a / 2 - .3, a / 2 + .3, .02) + .003, np.arange(-b / 2 - .3, b / 2 + .3, .02) + .003)
    Fx, Fy = ends(FC, a, X), ends(FC, b, Y); Gx, Gy = np.abs(X) < a / 2, np.abs(Y) < b / 2; Dx, Dy = Fx - Gx, Fy - Gy
    truth = Fx * Fy; asis = Gx * Gy + Dx * Gy + Gx * Dy; scaled = Gx * Gy + Dx * Gy * min(1, b / w) + Gx * Dy * min(1, a / w)
    e0, e1 = np.abs(asis - truth), np.abs(scaled - truth); on = Gx & Gy; j = np.unravel_index(np.argmax((e1 - e0) * on), e0.shape)
    print(f'  face {a:4.2f} x {b:4.2f} m: on the face the error (share of a big wall\'s echo) averages {e0[on].mean():.2f} as is, {e1[on].mean():.2f} edges scaled; worse at {100 * (e1 > e0 + .05)[on].mean():.0f} % of points, '
          f'most at ({X[j]:+.2f}, {Y[j]:+.2f}): {e0[j]:.2f} to {e1[j]:.2f}')
print('(3c) check of the "true" values: physical optics over the square face, antenna 22.5 m away, against a big wall\'s mirror echo 1/(2R)')
k = 2 * np.pi * FC / C0
for a in (.25, .5, 1.0):
    for x0 in (0.0, .4 * a):                                                  # mirror point at (x0, x0) from the face centre
        n = 240; u = -a / 2 + (np.arange(n) + .5) * a / n; r = np.sqrt((u[:, None] - x0) ** 2 + (u[None] - x0) ** 2 + R * R)
        po3 = abs((1j * FC / C0) * np.sum(R / r ** 3 * np.exp(-2j * k * r)) * (a / n) ** 2) * 2 * R
        print(f'  {a:4.2f} m face, mirror point {x0:.2f} m off centre both ways: PO {dB(po3):6.1f} dB, Fresnel product {dB(ends(FC, a, x0) ** 2):6.1f} dB')
