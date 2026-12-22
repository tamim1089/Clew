"""Bat: closed-form physical-optics echoes of small things against a person (-4 dBsm, measured by others), steel skin depth, clothes box, and the floor-corner term. Calculated."""
import os, sys
import numpy as np
lam = 3e8 / 3.2e9
db = lambda s: 10 * np.log10(s)
for s in (0.03, 0.05): print(f"flat metal plate {100*s:.0f} cm square, face on: {db(4*np.pi*(s*s)**2/lam**2):.1f} dBsm (person -4)")
a, L = 0.15, 1.0
print(f"upright cylinder r {a} m, {L} m: {db(2*np.pi*a*L*L/lam):.1f} dBsm, flat plate 0.3 x 1.0 m face on: {db(4*np.pi*(0.3*L)**2/lam**2):.1f} dBsm")
print(f"thin leg r 1.5 cm, 45 cm, side on: {db(2*np.pi*0.015*0.45**2/lam):.1f} dBsm (rough: radius is small against the wavelength)")
d = np.sqrt(2 * 7e-7 / (2 * np.pi * 3.2e9 * 4e-7 * np.pi)); print(f"steel skin depth {d*1e6:.1f} um, 1 mm sheet absorbs {8.686*1e-3/d:.0f} dB (mu_r taken as 1, the low case)")
for e in (0.001, 0.005, 0.01): print(f"antenna put back {1000*e:.0f} mm off: still echo left after subtraction {20*np.log10(min(2,abs(2*np.sin(2*np.pi*e/lam)))):.1f} dB")
f = np.linspace(1.6e9, 4.8e9, 401); er = 1.3 - 0.026j; n = np.sqrt(er); r = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * f / 3e8 * 0.4 * n)
print(f"box of clothes 40 cm (eps 1.3 assumed): echo {10*np.log10(np.mean(abs(r*(1-q*q)/(1-r*r*q*q))**2)):.1f} dB of a mirror, two ways through {20*np.log10(np.mean(abs((1-r*r)*q/(1-r*r*q*q)))):.1f} dB")
sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
import things_physics as T
for name, g, wd, z0, z1 in (("fridge", "metal", 0.8, 0.0, 1.8), ("washer", "metal", 0.6, 0.0, 0.85), ("wardrobe", "chipboard", 1.6, 0.0, 2.2)):
    out = []
    for h in T.ROWS:
        p = [T.peak(T.echo(T.R[g], -wd/2, wd/2, 0.0, z0, z1, h, 2.0, floor=fl)) for fl in (True, False)]
        out.append(f"row {h}: {20*np.log10(np.max(p[0])/np.max(p[1])):+.1f}")
    print(f"floor corner adds to {name} at 2 m (dB):", "; ".join(out))
