"""Raven wave 2: sums for docs/debate/audit/wave_raven.txt (calculated, nothing traced)."""
import numpy as np
C = 3e8; f = np.linspace(1.6e9, 4.8e9, 3201)          # our sweep
ph = 4 * np.pi * 0.03 * f / C                          # 3 cm depth error, two way
r = np.abs(1 - np.exp(1j * ph)) ** 2
print(f"P2.8.1 complex subtraction, 3 cm error: left over {10*np.log10(r.mean()):+.1f} dB of the echo (band mean); "
      f"{np.mean(r > 1)*100:.0f}% of the band gets louder. Strength only: depth error does not enter.")
def R(eps, a):
    s = np.sin(a); q = np.sqrt(eps - np.cos(a) ** 2)
    return abs((s - q) / (s + q)), abs((eps * s - q) / (eps * s + q))
for hb in (0.2, 1.5, 4.5):                             # target height; antenna 2.8 m, 22.5 m to the house
    a = np.arctan((2.8 + hb) / 22.5)
    w = R(78 - 10j, a)
    for e in (3, 4, 8):
        g = R(e, a)
        print(f"P3.1.17 target {hb} m, soil eps {e}: water against soil, horizontal {20*np.log10(w[0]/g[0]):+.1f} dB, vertical {20*np.log10(w[1]/g[1]):+.1f} dB per bounce")
for ha in (2.8, 4.5, 6.0):                             # ray crosses the slab inside the house only beyond this depth
    for ceil in (2.8, 3.3):
        d = 22.5 * ceil / (ha - ceil) if ha > ceil else None
        print(f"P3.2.13 antenna {ha} m, slab {ceil} m: ray to the ground floor goes through the slab only deeper than {'never' if d is None else f'{d:.0f} m'}")
print(f"P2.9.13 4.1 m mast {1.62} kg + tripod about {1.8} kg = {1.62+1.8:.1f} kg")
