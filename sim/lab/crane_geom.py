"""Crane's geometry sums for audited rows P4.6.1, P4.7.5, P4.7.13. Calculated, straight rays, nothing traced. Radar 20 m outside a garden wall; G502 face 21.8 m (front) or 22.5 m (west) from it."""
import numpy as np
REPEAT = 299792458 / 2 / 8e6                          # 8 MHz tones: depth repeats every 18.74 m
for side, d in (("front", 21.8), ("west", 22.5)):
    for h in (2.3, 2.8):
        print(f"{side} antenna {h} m: ground straight below reads {h - d + REPEAT:+.2f} m from the face (minus is in front) | wall-foot corner reads {np.hypot(d, h) - d:.2f} m behind the face")
for h in (4.5, 6.0, 8.0, 10.0):
    y = h - (h - 4.5) * 22.5 / 27.5; z = h - (h - 1.0) * 22.5 / 27.5
    print(f"antenna {h} m: ray to an upper wall 5 m inside, 4.5 m up, crosses the face at {y:.2f} m (roof 7 m, parapet above it) | ray to 1.0 m up crosses at {z:.2f} m")
