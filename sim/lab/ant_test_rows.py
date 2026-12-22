"""Two test rows decided by hand calculation. Calculated.
P8.1.11: the wave that runs round a body. Exact series for a metal cylinder (stronger creeping wave than any lossy body), radius 0.15 m, 1.6 to 4.8 GHz; the two echoes are told apart by their delay.
P8.4.11: gypsum plaster on both faces of a hollow block (ITU-R P.2040 plasterboard), extra loss one way, band by band."""
import numpy as np
from scipy.special import jv, jvp, hankel2, h2vp
C0 = 299792458.0; f = np.linspace(1.6e9, 4.8e9, 1601); k = 2 * np.pi * f / C0; a = 0.15
m = np.arange(0, 60)[:, None]; e = np.where(m == 0, 1, 2) * (-1.0) ** m
for name, c in (("field along the body (TM)", -jv(m, k * a) / hankel2(m, k * a)), ("field across the body (TE)", -jvp(m, k * a) / h2vp(m, k * a))):
    s = (e * c).sum(0) * np.sqrt(2j / (np.pi * k)); n = 1 << 15; p = np.abs(np.fft.ifft(s * np.hanning(len(f)), n=n)); d = np.fft.fftfreq(n, f[1] - f[0]) * C0          # path length against the axis
    spec = p[np.abs(d + 2 * a) < .08].max(); late = p[np.abs(d - np.pi * a) < .10].max()
    print(f"creeping wave, a = {a} m, {name}: front echo at {-2 * a:.2f} m, round-the-back echo at {np.pi * a:.2f} m of path, {20 * np.log10(late / spec):.1f} dB against the front echo")
def thru(layers, fr):
    M = np.eye(2, dtype=complex); w = 2 * np.pi * fr
    for d_, eps in layers:
        er, sig = eps(fr / 1e9); nn = np.sqrt(er - 1j * sig / (w * 8.8541878128e-12)); q = w / C0 * nn * d_; M = M @ np.array([[np.cos(q), 1j * np.sin(q) / nn], [1j * nn * np.sin(q), np.cos(q)]])
    return 2 / (M[0, 0] + M[0, 1] + M[1, 0] + M[1, 1])
conc = lambda g: (5.24, .0462 * g ** .7822); plb = lambda g: (2.73, .0085 * g ** .9395); mix = lambda g: (1 + 4.24 * .25, .0462 * g ** .7822 * .25)
block = [(.035, conc), (.13, mix), (.035, conc)]
for t in (.0125, .02):
    out = []
    for f0, f1 in ((1.6, 2.4), (2.4, 3.2), (3.2, 4.0), (4.0, 4.8)):
        lv = lambda L: -10 * np.log10(np.mean([abs(thru(L, x * 1e9)) ** 2 for x in np.linspace(f0, f1, 81)]))
        out.append(lv([(t, plb)] + block + [(t, plb)]) - lv(block))
    print(f"gypsum plaster {t * 1000:.1f} mm each face, extra loss one way by band (dB):", " ".join(f"{x:+.1f}" for x in out))
