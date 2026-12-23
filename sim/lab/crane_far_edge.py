"""Height needed above a garden wall, knife edge (ITU-R P.526 approximation J(v)). Calculated. Radar 20 m outside the wall, wall g m from the house face, loss there and back under 1 dB.
Ground floor: the face is a flat mirror, so the path runs to the image antenna 20 + 2g m behind the edge, two edges (rough). Upper floor: the ray rises to the point 3.5 m up on the face."""
import numpy as np
J = lambda v: 6.9 + 20 * np.log10(np.sqrt((v - .1) ** 2 + 1) + v - .1) if v > -.78 else 0.
v = np.linspace(-.78, 0, 781); vr = float(v[[J(x) <= .5 for x in v]].max()); C0 = .299792458
rad = lambda f, d1, d2: np.sqrt(C0 / f * d1 * d2 / (d1 + d2))          # first Fresnel radius, m
need = lambda f, d1, d2: -vr * rad(f, d1, d2) / np.sqrt(2)              # clearance above the edge, m
print(f"v for 0.5 dB one way: {vr:.2f}")
for f in (1.6, 3.2, 4.8):
    print(f"{f} GHz: clearance above the wall, ground floor: " + ", ".join(f"g {g} m: {need(f, 20, 20 + 2 * g):.2f}" for g in (1.8, 3.7)) + " | upper floor ray: " + ", ".join(f"g {g}: {need(f, 20, g):.2f}" for g in (1.8, 3.7)))
for h in (2.0, 2.5, 3.0):
    for f in (1.6, 3.2, 4.8):
        out = []
        for g in (1.8, 3.7):
            low = h + need(f, 20, 20 + 2 * g); up = (h + need(f, 20, g) - 3.5 * 20 / (20 + g)) / (1 - 20 / (20 + g))
            out.append(f"g {g}: ground {low:.2f}, upper {max(up, 0):.2f}")
        print(f"wall {h} m, {f} GHz, antenna height in m: " + " | ".join(out))
print("check against the simulated rows at 3.2 GHz (loss there and back, dB):", {n: round(2 * float(J((h - z) * np.sqrt(2) / rad(3.2, 20, 20 + 2 * g))), 1) for n, h, z, g in (("G501 2.8", 2.567, 2.8, 3.11), ("G504 2.8", 2.644, 2.8, 3.70), ("G502 2.3", 1.959, 2.3, 1.82))})
