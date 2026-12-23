"""Otter, round 3: sums only, no scan read. Calculated.
  P2.4.19 angle side echoes of a flat outer wall; P1.10.8 separated sender; expectation for the _over scans (antennas 0.5 and 1.0 m above the garden wall).
  python sim/lab/otter_batch.py"""
import numpy as np
lam, R0 = 299792458 / 3.2e9, 21.82
cell = 299792458 / 2 / 3.2e9
for z in (0.6, 1.2):
    near = min(np.hypot(R0 + z, dx) - R0 for dx in np.arange(0, 7, .1))
    print(f"[P2.4.19] focus {z} m behind a flat face: nearest sampled range is {near:.2f} m past the face echo = {near / cell:.0f} depth cells of {cell * 100:.1f} cm; no antenna position samples the face's own range")
th = np.arctan(6 / (R0 + 11.4 / 2))
print(f"[P1.10.8] sender on the far side, 12 m walks: half angle {np.degrees(th):.1f} deg, depth cell of a through picture about lambda/(1-cos) = {lam / (1 - np.cos(th)):.1f} m against 0.2 m needed")
r1 = np.sqrt(lam * 20 * 2.0 / 22.0)
for c in (0.5, 1.0): print(f"[OVER] antenna {c} m above the wall: first Fresnel radius there {r1:.2f} m, knife-edge v = {-c * np.sqrt(2) / r1:.1f} (below -0.78 means no edge loss)")
