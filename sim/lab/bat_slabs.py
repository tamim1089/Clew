"""Bat: straight-on loss and echo of flat layers over 1.6-4.8 GHz (and 2.4 GHz). Calculated; material values are assumed typical ones."""
import numpy as np
f = np.linspace(1.6e9, 4.8e9, 401); E0 = 8.854e-12
def water(f): return 5.2 + (76 - 5.2) / (1 + 2j * np.pi * f * 8.3e-12)
def slab(e, d):
    n = np.sqrt(e); r = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * f / 3e8 * d * n); den = 1 - r * r * q * q
    return r * (1 - q * q) / den, (1 - r * r) * q / den
db = lambda x: 10 * np.log10(np.mean(np.abs(x) ** 2) + 1e-30)
for name, e, d in (("dry blanket 4 cm (eps 1.3, tan .02)", 1.3 - .026j, .04), ("thick clothes 2 cm (eps 1.5, tan .03)", 1.5 - .045j, .02),
                   ("foam 20 cm (eps 1.05)", 1.05 - .001j, .2), ("wet towel as 2 mm water", water(f), .002), ("sweat-soaked blanket 20% water (eps 8-2j) 2 cm", 8 - 2j, .02),
                   ("books 25 cm (eps 2.6, tan .05)", 2.6 - .13j, .25), ("water 2 cm", water(f), .02), ("water 10 cm", water(f), .10),
                   ("kevlar vest 1 cm (eps 3.5, tan .02)", 3.5 - .07j, .01), ("ceramic plate 2 cm (eps 9.5, tan .001)", 9.5 - .01j, .02)):
    R, T = slab(np.ones_like(f) * e, d)
    print(f"{name:48s} echo {db(R):6.1f} dB  through, both ways {2 * db(T):7.1f} dB")
