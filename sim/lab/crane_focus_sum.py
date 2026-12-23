"""Does focusing over L metres of walk make a doorway a hole, and what does the flat wall lose? Calculated, 1D along the wall: sender and listener together at x, wall R away, data = sum over wall points of exp(-jk (x-x')^2/R)
(mirror wall, Kirchhoff), focused with the same phase, soft-edged stretch (Tukey 0.5). Wall 12 m long with a 1 m doorway in it.
  python sim/lab/crane_focus_sum.py"""
import numpy as np
C = .299792458; dx = .02; xw = np.arange(-6, 6, dx); door = np.abs(xw) < .5
def tukey(u): a = np.abs(u) * 2; return np.where(a > 1, 0, np.where(a < .5, 1, .5 + .5 * np.cos(2 * np.pi * (a - .5))))
for name, F in (("1.6 to 4.8 GHz", np.linspace(1.6, 4.8, 33)), ("0.5 to 1.5 GHz", np.linspace(.5, 1.5, 33))):
    for R in (29., 36.):
        print(f"{name}, wall {R:.0f} m: stretch for 0.3 m sharp (lambda R / 2 / 0.3) {C / F.mean() * R / .6:.1f} m; Fresnel radius {np.sqrt(C / F.mean() * R / 2):.1f} m")
        for L in (.45, 4., 8., 12.):
            xa = np.arange(-L / 2, L / 2 + 1e-9, .1); out = {}
            for x0 in (0., 2.0):
                for n, w in (("wall", np.ones_like(xw)), ("door", ~door * 1.)):
                    v = 0
                    for f in F:
                        k = 2 * np.pi * f / C; s = (np.exp(-1j * k * (xa[:, None] + x0 - xw[None, :]) ** 2 / R) * w).sum(1) * dx
                        v += (s * np.exp(1j * k * xa ** 2 / R) * (tukey(xa / L) if L > 1 else 1)).sum() / (tukey(xa / L).sum() if L > 1 else len(xa)) / np.sqrt(C / f * R / 2)
                    out[x0, n] = abs(v) / len(F)
            db = lambda a, b: 20 * np.log10(a / b)
            print(f"   stretch {L:5.2f} m: doorway centre {db(out[0, 'door'], out[0, 'wall']):+6.1f} dB against the same place with no door, {db(out[0, 'door'], out[2.0, 'door']):+6.1f} dB against wall 2 m beside | flat wall keeps {db(out[2.0, 'wall'], 1):+5.1f} dB, against noise {db(out[2.0, 'wall'] * np.sqrt(L), 1):+5.1f} dB")
