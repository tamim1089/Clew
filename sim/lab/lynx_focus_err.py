"""Doorway dip against antenna position error in depth, on Crane's 1D mirror-wall sum (sim/lab/crane_focus_sum.py): 12 m wall, 1 m doorway. Calculated, no scan.
Error is white (new at every 10 cm stop) or slow (smooth over about 2 m), rms in mm; median of 40 draws.
"seen" = doorway centre against wall 2 m beside in the same picture; "true" = against the same place with no door.
  python3 sim/lab/lynx_focus_err.py"""
import numpy as np
C = .299792458; dx = .02; xw = np.arange(-6, 6, dx); door = np.abs(xw) < .5
def tukey(u): a = np.abs(u) * 2; return np.where(a > 1, 0, np.where(a < .5, 1, .5 + .5 * np.cos(2 * np.pi * (a - .5))))
rng = np.random.default_rng(1); R = 29.; N = 40
def errors(xa, mm, kind):
    if not mm: return np.zeros((N, len(xa)))
    if kind == "white": e = rng.standard_normal((N, len(xa)))
    else:
        G = np.exp(-((xa[:, None] - np.arange(xa[0] - 3, xa[-1] + 3, .1)[None, :]) / 1.) ** 2)
        e = rng.standard_normal((N, G.shape[1])) @ G.T; e /= np.sqrt((G ** 2).sum(1))
    return e * mm * 1e-3
for name, F in (("1.6-4.8", np.linspace(1.6, 4.8, 33)), ("0.5-1.5", np.linspace(.5, 1.5, 33))):
    for L in (4., 8.):
        xa = np.arange(-L / 2, L / 2 + 1e-9, .1); w = tukey(xa / L); w /= w.sum(); S = {}
        for x0 in (0., 2.):
            for n, m in (("wall", np.ones_like(xw)), ("door", ~door * 1.)):
                S[x0, n] = np.array([(np.exp(-2j * np.pi * f / C * (xa[:, None] + x0 - xw[None, :]) ** 2 / R) * m).sum(1) * dx * np.exp(2j * np.pi * f / C * xa ** 2 / R) / np.sqrt(C / f * R / 2) for f in F])      # (tone, stop)
        print(f"{name} GHz, walk {L:.0f} m:")
        for kind in ("white", "slow"):
            line = []
            for mm in (0, 2, 5, 10, 20):
                e = errors(xa, mm, kind); ph = np.exp(-4j * np.pi * F[None, :, None] / C * e[:, None, :])      # (draw, tone, stop)
                v = {key: np.abs((ph * s[None] * w).sum(2).mean(1)) for key, s in S.items()}
                db = lambda a, b: np.median(20 * np.log10(a / b))
                line.append(f"{mm:2d} mm: seen {db(v[2., 'door'], v[0., 'door']):4.1f} true {db(v[0., 'wall'], v[0., 'door']):4.1f} wall {db(v[2., 'wall'], 1):+5.1f}")
            print(f"  {kind:5s} " + " | ".join(line))
