"""Fox: narrow things against a long mirror wall in a picture focused over a 12 m walk. CALCULATED, 27 m, 1.6-4.8 GHz, flat strips; pipe taken as a strip of width sqrt(r lambda/2)."""
import numpy as np
C = 299792458.0; R = 27.0; x = np.arange(-6, 6, .0005); ants = np.arange(-6, 6.01, .1); fr = np.linspace(1.6e9, 4.8e9, 51); tap = np.cos(np.pi / 2 * np.abs(ants) / 6) ** 2
def narrow(a):
    out = []
    for wid in (a, 12.0):
        s = x[np.abs(x) < wid / 2]; tot = 0
        for f in fr:
            k = 2 * np.pi * f / C
            tot = tot + tap @ (np.exp(-2j * k * np.sqrt((ants[:, None] - s[None]) ** 2 + R ** 2)).sum(1) * np.exp(2j * k * np.sqrt(ants ** 2 + R ** 2)))
        out.append(abs(tot))
    return 20 * np.log10(out[0] / out[1])
for name, a in (("10 cm wall end or lintel", .10), ("5 cm frame", .05), ("2 cm pipe", np.sqrt(.01 * .094 / 2)), ("0.8 m wall", .8)):
    print(f"{name}: width {a*100:.1f} cm, focused {narrow(a):.1f} dB against a long mirror wall")
