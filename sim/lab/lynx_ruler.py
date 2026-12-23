"""The house front as the ruler (levers 102, 103): each stop's inner-wall data is divided by the phase of that stop's front echo, so the depth error cancels and the place in depth is not needed.
What is left is the front's own shape. Same 1D mirror-wall sum as sim/lab/lynx_focus_err.py; inner wall 29 m with 1 m doorway, front 25 m. Calculated.
"per tone": divide tone by tone. "one length": one depth per stop, the middle over the tones.
  python3 sim/lab/lynx_ruler.py"""
import numpy as np
C = .299792458; dx = .02; xw = np.arange(-6, 6, dx); door = np.abs(xw) < .5
def tukey(u): a = np.abs(u) * 2; return np.where(a > 1, 0, np.where(a < .5, 1, .5 + .5 * np.cos(2 * np.pi * (a - .5))))
def echo(F, xa, R, z, a): return np.array([(np.exp(-2j * np.pi * f / C * ((xa[:, None] - xw[None, :]) ** 2 / R + 2 * z[None, :])) * a[None, :]).sum(1) * dx / np.sqrt(C / f * R / 2) for f in F])
win = lambda c: np.abs(xw - c) < .6
rng = np.random.default_rng(1); ripple = np.convolve(rng.standard_normal(len(xw) + 49), np.ones(50) / 50, "valid"); ripple *= .003 / ripple.std()
FRONT = {"flat": (0 * xw, np.ones_like(xw)), "plaster 3 mm uneven": (ripple, np.ones_like(xw)),
         "2 windows 15 cm deep": (np.where(win(-2.4) | win(2.1), .15, 0.), np.where(win(-2.4) | win(2.1), .4, 1.)),
         "window right before the door": (np.where(win(0.), .15, 0.), np.where(win(0.), .4, 1.))}
for name, F in (("1.6-4.8", np.linspace(1.6, 4.8, 33)), ("0.5-1.5", np.linspace(.5, 1.5, 33))):
    for L in (4., 8.):
        xa = np.arange(-L / 2, L / 2 + 1e-9, .1); w = tukey(xa / L); w /= w.sum()
        back = lambda x0: np.exp(2j * np.pi * F[:, None] / C * xa[None, :] ** 2 / 29.)
        S = {(x0, n): echo(F, xa + x0, 29., 0 * xw, m) * back(x0) for x0 in (0., 2.) for n, m in (("wall", np.ones_like(xw)), ("door", ~door * 1.))}
        print(f"{name} GHz, walk {L:.0f} m:")
        for front, (z, a) in FRONT.items():
            line = []
            for how in ("per tone", "one length"):
                v = {}
                for (x0, n), s in S.items():
                    r = echo(F, xa + x0, 25., z, a) / echo(F, xa + x0, 25., 0 * xw, np.ones_like(xw)); ph = np.angle(r)
                    if how == "one length": ph = 2 * np.pi * F[:, None] / C * np.median(ph / (2 * np.pi * F[:, None] / C), 0)[None, :]
                    v[x0, n] = np.abs((s * np.exp(-1j * ph) * w).sum(1).mean())
                db = lambda p, q: 20 * np.log10(p / q)
                line.append(f"{how}: seen {db(v[2., 'door'], v[0., 'door']):5.1f}, true {db(v[0., 'wall'], v[0., 'door']):5.1f} dB")
            print(f"  {front:30s} " + " | ".join(line))
