"""How wrong is it that sim/walk.py takes the reflection of every wall at 3.2 GHz only (sc.frequency = FC)? Slab, straight on, calculated.
Per material: reflection at 3.2 GHz (what the scans use), true reflection in the four band parts, and the strength of the echo peak over the whole band (true against used)."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
os.environ.setdefault("VILLA", "G501"); os.environ.setdefault("HARD", "1")
import numpy as np, villa as V
F = np.linspace(1.6e9, 4.8e9, 401); E0 = 8.8541878e-12; ED = np.array([1.6, 2.4, 3.2, 4., 4.8]) * 1e9
def r(eps, sig, t, f):
    e = eps - 1j * sig(f / 1e9) / (2 * np.pi * f * E0); n = np.sqrt(e); g = (1 - n) / (1 + n); q = np.exp(-2j * 2 * np.pi * f / 299792458. * n * t); return g * (1 - q) / (1 - g * g * q)
sg = float(V.hb_sigma(3.2e9)); M = {"block 20 cm (this villa's damp)": (V.HB_EPS, lambda f: sg, .20), "block 10 cm, inner wall": (V.HB_EPS, lambda f: sg, .10), "door leaf, wood 3 cm": (1.99, lambda f: .0047 * f ** 1.0718, .03),
     "chipboard 1.8 cm": (2.58, lambda f: .0217 * f ** .78, .018), "plasterboard 1.25 cm": (2.73, lambda f: .0085 * f ** .9395, .0125), "glass 6 mm": (6.31, lambda f: .0036 * f ** 1.3394, .006), "concrete 20 cm": (5.24, lambda f: .0462 * f ** .7822, .20)}
db = lambda a: 20 * np.log10(np.abs(a) + 1e-9); w = np.hanning(403)[1:-1]; t = np.arange(-2e-9, 6e-9, 1e-11); K = np.exp(2j * np.pi * np.outer(t, F - 3.2e9))
if __name__ == "__main__":
    print(f"{'material':34s} used   true in 1.6-2.4, 2.4-3.2, 3.2-4.0, 4.0-4.8 GHz   peak over the band, true minus used | tilt low minus high half")
    for n, (e, s, th) in M.items():
        R = r(e, s, th, F); u = r(e, s, th, np.array([3.2e9]))[0]; b = [10 * np.log10(np.mean(np.abs(R[(F >= a) & (F <= c)]) ** 2)) for a, c in zip(ED[:-1], ED[1:])]; pk = np.abs(K @ (w * R)).max() / np.abs(w * u).sum()
        print(f"{n:34s} {db(u):6.1f} [{' '.join(f'{x:6.1f}' for x in b)}]  {db(pk):+5.1f} dB | {np.dot(b, [1.5, .5, -.5, -1.5]) / 2.5:+5.1f} dB")
