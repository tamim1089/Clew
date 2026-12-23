"""Fox: the numbers in my geometry rows, from the 20 m stand. CALCULATED. Stand: facade 22.1 m from the antennas, inner points 27 m, 3.2 GHz. Prints "ID value unit"."""
import numpy as np
c = 3e8; lam = c / 3.2e9; R0 = 22.1; R = 27.0; L = lambda x: 20 * np.log10(x)
def p(i, v, u): print(i, v, u)
r = (np.sqrt(5.24) - 1) / (np.sqrt(5.24) + 1)
p("P1.1.16", f"{-2 * L(r) + L((R + 4) / R):.1f}", f"dB more for one repeat between block walls 4 m apart (two extra reflections {-2 * L(r):.1f}, spread {L((R + 4) / R):.1f}); at 5 m from the radar {-2 * L(r) + L(9 / 5):.1f}")
for i, t, q, x0 in (("P1.1.19", -3.0, 8.0, 15.0), ("P1.1.20", 2.0, 2.5, 4.0)):  # antenna positions t, q along the street; side wall plane at x0
    img = np.array([2 * x0 - t, -R0]); rx = np.array([q, -R0]); hit = rx + (x0 - q) / (img[0] - q) * (img - rx)
    p(i, f"{hit[1]:.1f}", "m: depth of the mirror point on a side wall (0 = facade, negative = outside the house)")
narrow = {}
exec(open("sim/lab/fox_focus_narrow.py").read().split("for name, a in")[0], narrow)
p("P1.2.1", f"{narrow['narrow'](.10):.1f}", "dB: 10 cm end face against a long mirror wall, focused over a 12 m walk")
rep = c / (2 * 8e6)
p("P1.4.1", f"{2 * rep - R0 - 15:.2f}", f"m behind the back wall: second leak copy at {2 * rep:.2f} m range, first at {rep:.2f}")
m = lambda d: L(lam / (8 * np.pi * d))
p("P1.4.2", f"{m(1):.0f} {m(R0):.0f}", "dB of what we send at 1 m and 22.1 m (perfect mirror, isotropic antennas)")
p("P1.4.8", f"{41 - rep - R0:.1f} {56 - rep - R0:.1f}", f"m depth inside: fold of ranges 41 and 56 m (range {41 - rep:.1f} to {56 - rep:.1f} m)")
ang = lambda deg: 4 * 15 * np.sin(np.radians(deg)) / lam
p("P1.6.2", f"{ang(20):.0f} {ang(45):.0f}", "angles at 20 and 45 degrees each way, 15 m scene")
p("P1.6.3", f"{100 * lam * R / (2 * 2):.0f} {100 * lam * R / (2 * 5.5):.0f}", "cm height cell for spans 2 and 5.5 m")
k1, k2 = 4 * np.pi * 1.6e9 / c, 4 * np.pi * 4.8e9 / c
modes = lambda sec: 1.44 * sec / 2 * (k2 ** 2 - k1 ** 2) / (2 * np.pi) ** 2
near, side = 2 * np.arctan(7.5 / 5), 2 * np.arctan(10 / R)
p("P1.6.7", f"{modes(side):.0f} {modes(near):.0f}", f"modes one side far and near (sector {np.degrees(side):.0f} and {np.degrees(near):.0f} degrees)")
p("P1.6.8", f"{4 * modes(side):.0f} {4 * side / (2 * np.pi):.2f}", "modes four sides far (no overlap between sides), and share of the near four-side count")
bits = 160000 * np.log2(7) * np.sin(np.radians(20)) / np.sin(np.radians(45))
p("P1.6.11", f"{bits:.0f}", "bits a side at the same assumed 8 dB a number (angle factor sin20/sin45)")
p("P1.6.19", f"{100 * lam * R / (2 * 20):.1f} {100 * c / 4.8e9 * R / (2 * 20):.1f}", "cm antenna spacing for a 20 m walk at 3.2 and 4.8 GHz")
# after Otter's recheck: a 10 cm wall as a lossless slab (both faces), and the fold of things nearer than the house
F = np.linspace(1.6e9, 4.8e9, 401); n = np.sqrt(5.24); r1 = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * F / c * n * .10)
R10 = 10 * np.log10(np.mean(np.abs(r1 * (1 - q * q) / (1 - r1 * r1 * q * q)) ** 2))
p("P1.1.16", f"{-2 * R10 + L((R + 4) / R):.1f}", f"dB more for one repeat between 10 cm block walls (each bounce {R10:.1f}, band mean, lossless)")
p("P1.4.8", f"{R0 - rep:.1f} {R0 + 15 - rep:.1f}", "m from the radar, any direction: also folds onto depths 0 to 15 m")
# after the audit: rows that quoted numbers computed at 1 to 6 m
import sys; sys.path[:0] = ["sim/lab"]
from fox_echoes import plate, cyl
w = [plate(1, 3, d) for d in (R0, R)]
p("P1.4.10", f"{w[0] - plate(.05, 2.1, R0):.1f} {w[1] - plate(.05, 2.1, R):.1f}", f"dB a 5 cm bar is under a 1 x 3 m wall at 22.1 and 27 m, one antenna place; focused over 12 m {narrow['narrow'](.05):.1f} dB against a long wall")
p("P1.1.9", f"{cyl(.008, 3, R0):.1f} {cyl(.008, 3, R):.1f}", f"dB a 16 mm bar against a mirror at 22.1 and 27 m, one place; focused over 12 m {narrow['narrow'](np.sqrt(.008 * lam / 2)):.1f}")
p("P1.2.4", f"{0.7 * 28 / 27:.2f}", "m of wall a 0.7 m fridge covers, 1 m in front of the wall, antenna 27 m from the fridge")
