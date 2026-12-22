"""Bee: the small sums behind my 20 m rows. Calculated, nothing simulated. Camera sizes are assumed, not a chosen product."""
import numpy as np
R = 22.0                                                                     # m, radar or camera to the house face
for name, px, fov in (("thermal 160 px, 57 deg", 160, 57), ("thermal 640 px, 45 deg", 640, 45), ("phone 4000 px, 70 deg", 4000, 70)):
    s = 2 * R * np.tan(np.radians(fov / 2)) / px; print(f"{name}: {100 * s:.1f} cm a pixel at {R:.0f} m, a 20 cm column is {0.2 / s:.1f} px")
print(f"sound, spreading only: {20 * np.log10(R / 1.0):.0f} dB weaker at {R:.0f} m than at 1 m")
print(f"eye 1.7 m, 20 m before a 2.5 m garden wall, house 2 m behind it: sight passes the wall top and reaches the house only above {1.7 + (2.5 - 1.7) * 22 / 20:.1f} m")
