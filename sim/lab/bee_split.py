"""Bee: Lynx's two-box stance on a row of villas. Calculated (flat finite mirrors, Fresnel integrals), nothing simulated. 2.45 GHz.
0 dB = the mirror echo of an endless front wall. Boxes stand on a line d metres from the house faces, halfway point at x (0 = our house's left end, house 15 m wide).
Houses 7 m high in one front line (worst case), gap g between houses, garden walls hg high standing c metres in front of the faces. Run: python sim/lab/bee_split.py"""
import numpy as np
from scipy.special import fresnel
lam = 0.122; W = 15.0; H = 7.0
def strip(a, b, d):  # share of the full mirror field from a strip a..b (metres from the mirror point), both boxes d from the plane
    k = np.sqrt(2 / lam * 2 / d); S1, C1 = fresnel(a * k); S2, C2 = fresnel(b * k); return ((C2 - C1) + 1j * (S2 - S1)) / (1 + 1j)
def house(x, d, g, z):  return sum(strip(x0 - x, x0 + W - x, d) for x0 in (-(W + g), 0.0, W + g)) * strip(-z, H - z, d)
def garden(d, c, hg, z): return strip(-200, 200, d - c) * strip(-z, hg - z, d - c) * d / (d - c)
db = lambda v: 20 * np.log10(max(abs(v), 1e-6))
if __name__ == "__main__":
    print("house faces only, halfway point x -> dB against an endless wall")
    for d in (12, 22):
        print(f" d={d} m: on our house {db(house(7.5, d, 4.5, 2.8)):.0f} | neighbour's face, 16 m past the middle {db(house(23.5, d, 4.5, 2.8)):.0f} | " +
              " | ".join(f"gap {g} m, middle of it {db(house(W + g / 2, d, g, 2.8)):.0f} (worst 0.5 m off: {max(db(house(W + g / 2 + o, d, g, 2.8)) for o in (-.5, .5)):.0f})" for g in (1.5, 3.3, 4.5, 6.5)) +
              f" | lone house, 3 m past its end {db(strip(-W - 3, -3, d) * strip(-2.8, H - 2.8, d)):.0f}")
    print("garden wall 2 m in front of the faces (full length), boxes at height z")
    for hg in (2.0, 2.5):
        print(f" wall {hg} m: " + " | ".join(f"z={z} m: {db(garden(22, 2, hg, z)):.0f} dB at 22 m, {db(garden(12, 2, hg, z)):.0f} at 12 m" for z in (2.8, 3.5, 4.5)))
    for bk in (15, 30): print(f"surface {bk} m behind the faces seen through a gap: {db(22 / (22 + bk)):.0f} dB before the gap's own loss")
