"""Bat: numbers for my 20 m rows, block 1. Calculated, straight lines and link sums only; no far trace. Usage: python bat_far_block1.py"""
import numpy as np
c = 299792458.0; F0 = 22.1
for step in (8e6, 4e6):
    R = c / (2 * step); print(f"tone step {step / 1e6:g} MHz: repeats every {R:.2f} m; things {F0 - R:.1f} to {F0 + 15 - R:.1f} m from the antennas land inside the house (22.1 to 37.1 m)")
r = 27 - c / (2 * 8e6); d = 40 * np.log10(27 / r)
print(f"a walker {r:.1f} m in front of the antennas is drawn 5 m inside; he is {d:.0f} dB stronger by distance and has no outer wall (25 dB): {d + 25:.0f} dB over our person. Behind the antennas, back lobe 13 to 28 dB each antenna: {d + 25 - 56:.0f} to {d + 25 - 26:.0f} dB")
for a in (2.8, 6.0):
    for h in (.2, 1.7): print(f"roof 7 m, antenna {a} m, house face {F0} m away: a point {h} m over the roof is in sight up to {F0 * h / (7 - a):.1f} m in from the edge")
print("noise budget, breathing line, 25 mW, 120 s, 5 m inside behind the outer wall: 63 dB (claude_far_sums) - 15 dB for the line = 48 dB over noise; sitting -12 = 36")
for n, x in (("one inner wall, 17 to 20 dB", 20), ("wet tiled wall, 8 dB each way", 16), ("chipboard front, 3 dB", 3)): print(f"  sitting behind {n}: {36 - x} dB left")
print(f"two bodies 0.3 m apart side by side at 27 m: sideways cell of a standing unit (0.85 m of antennas) {0.094 * 27 / 1.7:.1f} m")
