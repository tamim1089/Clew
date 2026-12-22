"""Beaver: what a drone at 4.5 to 6 m, 20 m outside the garden wall, gets from the stairs and slabs. CALCULATED with
physical optics, no wall losses, concrete faces. Stairs as in the villa model: 14 steps, run 0.28, rise 0.25, 1.6 m wide,
rising away from the front; slabs 0.20 m at 3.5 and 7.0 m. Front look, garden 2.1 m, stair foot 0.6 m inside."""
import numpy as np
C = 299792458.0; RUN, RISE, WIDE, N, Y0 = 0.28, 0.25, 1.6, 14, 0.6
G2 = abs((1 - np.sqrt(5.24)) / (1 + np.sqrt(5.24))) ** 2                        # concrete face, straight on
R0 = 20 + 2.1 + Y0                                                              # flat distance radar -> first riser
db = lambda x: 10 * np.log10(x)

print("drone | GHz | one step, m2: corner (riser + tread), riser off its mirror angle | all 14, dB over one person 0.3 m2 | under an inner wall")
for h in (4.5, 6.0):
    for f in (1.6e9, 3.2e9, 4.8e9):
        lam = C / f; k = 2 * np.pi / lam; corner, plate, rng = [], [], []
        for s in range(N):
            R = R0 + s * RUN; z = (s + 0.5) * RISE; th = np.arctan((h - z) / R)
            A = 2 * min(RUN * np.sin(th), RISE * np.cos(th)) * WIDE if th > 0 else 0.0
            corner.append(4 * np.pi * A ** 2 / lam ** 2 * G2 ** 2)
            a = max(RISE - RUN * np.tan(max(th, 0)), 0.0); x = k * a * np.sin(th)
            plate.append(4 * np.pi * (a * WIDE) ** 2 / lam ** 2 * np.sinc(x / np.pi) ** 2 * np.cos(th) ** 2 * G2)
            rng.append(np.hypot(R, h - s * RISE))
        each = np.add(corner, plate); wall = np.pi * np.hypot(R0 + 2, h - 1.5) ** 2 * 0.1
        print(f"{h:4.1f} m | {f / 1e9:.1f} | {np.median(corner):5.2f}, {np.median(plate):5.2f} (median step) | {db(each.sum() / 0.3):+5.0f} dB, "
              f"one step {db(np.median(each) / 0.3):+4.0f} dB | {db(wall / np.median(each)):4.0f} dB a step")
    d = np.diff(rng)
    print(f"        steps lie {d.min() * 100:.0f} to {d.max() * 100:.0f} cm apart in range (cell 4.7 cm); height cell with 1.5 m between the two drone heights: "
          f"{C / 3.2e9 * np.hypot(R0 + 2, h) / (2 * 1.5):.1f} m; ray meets the 3.5 m slab at {np.degrees(np.arctan((h - 3.5) / (R0 + 4))):.1f} degrees")
