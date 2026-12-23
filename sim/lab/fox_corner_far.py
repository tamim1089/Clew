"""Fox: floor-wall corner against one face seen square on, at the angles of the 20 m stand. Reflection factors only (same area), flat half spaces, eps 5.24 floor and wall. CALCULATED."""
import numpy as np
def fres(eps, graze, pol):
    s, c = np.sin(graze), np.cos(graze); q = np.sqrt(eps - c * c)
    return ((s - q) / (s + q) if pol == "H" else (eps * s - q) / (eps * s + q)) ** 2
face = fres(5.24, np.pi / 2, "H")
for h in (2.3, 2.8, 8.0, 10.0):
    t = np.arctan(h / 27)
    print(f"P1.1.3 antenna {h} m, {np.degrees(t):.1f} deg down:", " ".join(f"{p} {10 * np.log10(fres(5.24, t, p) * fres(5.24, np.pi / 2 - t, p) / face):.1f} dB" for p in "HV"))
print(f"P1.8.12 a straight line passes both east openings from {np.degrees(np.arctan((6.34 - 5.72) / 1.63)):.0f} to {np.degrees(np.arctan((7.25 - 4.31) / 1.63)):.0f} degrees off square")
