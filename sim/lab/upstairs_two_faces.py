"""Two mirror touches in a row, unfolded into two openings one leg l apart (paraxial, separable): the exact double integral against the product of the two single factors and against the smaller one alone.  python sim/lab/upstairs_two_faces.py"""
import numpy as np
from scipy.special import fresnel

def one(a, b, s1, s2, lam):
    k = np.sqrt(2 * (1 / s1 + 1 / s2) / lam); S0, C0 = fresnel(k * a); S1, C1 = fresnel(k * b); return ((C1 - C0) - 1j * (S1 - S0)) / (1 - 1j)

def two(a1, b1, a2, b2, s1, l, s2, lam):
    n = max(int((b1 - a1) / (np.sqrt(lam * l) / 40)), 400); x = a1 + (np.arange(n) + .5) * (b1 - a1) / n; m = 1 / l + 1 / s2; c = x * s2 / (s2 + l); k = np.sqrt(2 * m / lam)
    S0, C0 = fresnel(k * (a2 - c)); S1, C1 = fresnel(k * (b2 - c)); inner = ((C1 - C0) - 1j * (S1 - S0)) * np.sqrt(lam / (2 * m))
    return (np.exp(-1j * np.pi / lam * (x ** 2 / s1 + x ** 2 / (s2 + l))) * inner).sum() * (b1 - a1) / n / (-1j * lam * np.sqrt(s1 * l * s2 / (s1 + l + s2)))

lam, s = 299792458.0 / 3.2e9, 22.5; dB = lambda x: 20 * np.log10(abs(x))
print("3.2 GHz, 22.5 m each side; openings in m, the same width 1.2 m on both; error of each rule in dB")
for name, A, B in (("step corner: 0.17 and 0.25 from the crease", (0, .17), (0, .25)), ("small corner: 0.05 and 0.4 from the crease", (0, .05), (0, .4)), ("two 0.3 boards in line", (-.15, .15), (-.15, .15)), ("0.3 board behind a 2.5 face", (-.15, .15), (-1.25, 1.25))):
    for l in (.02, .1, .5, 2.0, 8.0):
        along = two(-.6, .6, -.6, .6, s, l, s, lam); exact = along * two(*A, *B, s, l, s, lam)
        f1 = one(-.6, .6, s + 0, s + l, lam) * one(*A, s, s + l, lam); f2 = one(-.6, .6, s + l, s, lam) * one(*B, s + l, s, lam)
        print(f"  {name:44s} leg {l:5.2f} m: exact {dB(exact):6.1f} dB | product {dB(f1 * f2) - dB(exact):+6.1f} | smaller only {min(dB(f1), dB(f2)) - dB(exact):+6.1f}   (leg x lambda / a^2 = {l * lam / min(A[1] - A[0], B[1] - B[0]) ** 2:.1f})")
