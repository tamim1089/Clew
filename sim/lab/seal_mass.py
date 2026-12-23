"""Seal: the small sums behind the mass-solving rows of 23 December. Calculated."""
import numpy as np
print(f"P9.2.10 body field change, dipole 1/r^3, 1 m to 22 m: {60 * np.log10(22):.0f} dB weaker")
print(f"P9.5.6 steel, moment 100 A m2 (assumed, generous), at 22 m: {1e-7 * 2 * 100 / 22 ** 3 * 1e9:.1f} nT")
for s in (2, .1): print(f"P9.5.8/9 detail of size {s} m seen from 22 m changes a quasi-static field by about (s/r)^2 = {100 * (s / 22) ** 2:.3f} %")
# P9.5.10 two electrodes about 20 m outside: share of the voltage across feet 0.3 m apart 22 m away, electrode radius 1 cm, uniform ground
share = .3 * .01 / (22 ** 2); print(f"P9.5.10 foot voltage share {share:.1e}, resistance change at most {100 * share ** 2 * 500 / 3000:.1e} %")
for bits, name in ((10, "half"), (23, "single")): print(f"P8.9.15 {name}: spacing of numbers at 250 ns is {2 ** (7 - bits)} ns; one 4.8 GHz period is {1 / 4.8:.3f} ns")
for f, mb in (("west", 6.7), ("front", 8.4)): print(f"P8.9.19 {f} raw file {mb} MB")
print(f"four sides about 30 MB: under 3 minutes above {30 * 8 / 180:.1f} Mbit/s")

# P9.3.15 40 kHz through a 1 cm x 1 m door gap from 22 m, ISO 9613-1 air loss (20 C, 50 % humidity). Source 115 dB SPL at 0.3 m, person 2 m behind the gap with 0.5 m2 echo area: assumed
def absorb(f, T=293.15, rh=50.):
    h = rh * 10 ** (-6.8346 * (273.16 / T) ** 1.261 + 4.6151); o = 24 + 4.04e4 * h * (.02 + h) / (.391 + h); n = (T / 293.15) ** -.5 * (9 + 280 * h * np.exp(-4.17 * ((T / 293.15) ** (-1 / 3) - 1)))
    return 8.686 * f * f * (1.84e-11 * (T / 293.15) ** .5 + (T / 293.15) ** -2.5 * (.01275 * np.exp(-2239.1 / T) / (o + f * f / o) + .1068 * np.exp(-3352 / T) / (n + f * f / n)))
a = absorb(40000.); gap = 10 * np.log10(.01); far = 10 * np.log10(2 * np.pi * 22 ** 2) + 22 * a
at_gap = 115 + 20 * np.log10(.3 / 22) - 22 * a; back = at_gap + gap - 10 * np.log10(2 * np.pi * 4) + 10 * np.log10(.5 / (4 * np.pi * 4)); out = back + gap - far
print(f"P9.3.15 air loss {a:.2f} dB/m; at the gap {at_gap:.0f} dB SPL; person echo back at 22 m {out:.0f} dB SPL; with 40 dB adding up {out + 40:.0f}")
# P8.9.8: front yard depth of five generated villas, villa.GAPS['front'] with VILLA=G501..G505, HARD=1
print("P8.9.8 front yard m: G501 3.11, G502 1.82, G503 2.39, G504 3.70, G505 2.92")
