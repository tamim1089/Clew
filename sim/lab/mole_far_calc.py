"""Mole: how sharply a 0.9 m doorway shows from 20 m outside the garden wall. Calculated (1D physical optics along the wall, monostatic walk, no noise, no clutter)."""
import numpy as np
from scipy.special import fresnel
C = 299792458.0; e0 = 8.854e-12
f = np.linspace(1.6e9, 4.8e9, 41); k = 2 * np.pi * f / C


def slab(eps, sig, d):
    e = eps - 1j * sig / (2 * np.pi * f * e0); n = np.sqrt(e); r = (1 - n) / (1 + n); q = np.exp(-2j * k * d * n)
    return r * (1 - q) / (1 - r * r * q)


wall = slab(3.5, 0.0543 * (f / 1e9) ** 0.268, 0.10) * np.exp(2j * k * 0.05)
LEAF = dict(open=0 * f, wood=slab(1.99, 0.0047 * (f / 1e9) ** 1.0718, 0.035) * np.exp(2j * k * 0.0175), steel=-np.ones_like(f) * np.exp(2j * k * 0.02))
xs = np.arange(-1.0, 9.0, 0.01)          # the wall itself
u = np.arange(1.5, 6.5, 0.02)            # where we ask
door = (xs >= 3.55) & (xs < 4.45)        # 0.9 m doorway, middle at 4.0 m
print("mean echo of the leaf against the block wall, dB:", {n: round(float(10 * np.log10(np.mean(abs(v) ** 2) / np.mean(abs(wall) ** 2))), 1) for n, v in LEAF.items() if n != "open"})
for depth in (5.0, 8.0):
    for walk in (12.0,):
        ants = np.arange(-0.5, walk - 0.5 + 1e-9, 0.1); R = 22.1 + depth
        def path(x): return np.sqrt((ants[:, None] - x[None]) ** 2 + R ** 2)
        P = path(xs); Q = path(u)
        taper = np.cos(np.pi / 2 * np.clip(np.abs(ants[:, None] - u[None]) / 6.0, 0, 1)) ** 2
        def image(leaf):
            out = 0
            E = [np.exp(-2j * k[i] * P) @ np.where(door, leaf[i], wall[i]) * 0.01 for i in range(len(f))]
            for i in range(len(f)):
                out = out + np.einsum("a,au->u", E[i], taper * np.exp(2j * k[i] * Q))
            return np.abs(out / taper.sum(0))
        ref = image(wall)
        print(f"\ndoor {depth:.0f} m inside ({R:.0f} m away), walk {walk:.0f} m: focused width lambda R / (2 L) = {0.094 * R / (2 * walk) * 100:.0f} cm at 3.2 GHz")
        for name, leaf in LEAF.items():
            d = 20 * np.log10(image(leaf) / ref + 1e-9); mid = np.median(d[np.abs(u - 4.0) < 0.15])
            inside = u[(np.abs(u - 4.0) < 1.0) & (d < -6)]
            left = (u > 2.8) & (u < 4.0); lv = d[left]; lu = u[left]
            if mid < -6:
                half = lambda q: lu[np.argmax(lv < q)]
                edge = half(20 * np.log10(0.25)) - half(20 * np.log10(0.75))          # amplitude 75 % to 25 %
                print(f"  {name:5s}: middle {mid:6.1f} dB against solid wall; below -6 dB over {inside.max() - inside.min() if len(inside) else 0:.2f} m of the 0.9; edge falls (75 to 25 %) in {edge * 100:.0f} cm")
            else:
                print(f"  {name:5s}: middle {mid:6.1f} dB against solid wall; largest drop {d[np.abs(u - 4) < 0.6].min():.1f} dB")
print("\nheight: a level wall returns its echo only level, so the spot looked at is at the antenna's height, and it is tall: one Fresnel radius sqrt(lambda R / 2) =", round(float(np.sqrt(0.094 * 27 / 2)), 2), "m")
print("row height -> share of the echo left in an OPEN doorway (part above the 2.1 m door top), dB")
for h in (1.2, 1.5, 2.3, 2.8):
    for R in (27.0, 30.0):
        v = (2.1 - h) * 2 / np.sqrt(0.094 * R); S, Cv = fresnel(v)
        a = np.hypot(0.5 - Cv, 0.5 - S) / np.sqrt(2)
        print(f"  {h} m at {R:.0f} m: {20 * np.log10(a):6.1f} dB")
