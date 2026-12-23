"""Claude: the false echo 1.2 to 1.36 m behind the face is the roof edge heard with one leg over the ground (named by sim/lab/raven_who.py on G903: roof beam top at 7.00 m, ground 15.4 m in front of the house, two mirror-image paths of -43 dB that add up to -37).
Depth from the geometry alone, nothing fitted: half of (straight way to the edge + way to the edge by the ground), minus the distance to the face. Compared with the stored scans' peaks (claude_wrap_check.py). SIMULATED scans, CALCULATED depth."""
from math import hypot
H = 7.0
SEEN = [("G901 back", 22.59, 2.81, 1.20), ("G901 back", 22.59, 3.31, 1.26), ("G901 front", 23.59, 2.81, 1.16), ("G901 front", 23.59, 3.31, 1.22), ("G902 back", 22.09, 3.33, 1.30), ("G902 back", 22.09, 3.83, 1.36),
        ("G902 front", 22.32, 3.33, 1.28), ("G902 front", 22.32, 3.83, 1.36), ("G903 back", 22.89, 3.43, 1.28), ("G903 back", 22.89, 3.93, 1.34), ("G903 front", 22.58, 3.43, 1.28), ("G903 front", 22.58, 3.93, 1.36)]
def depth(R, z, H=H): return (hypot(R, H - z) + hypot(R, H + z)) / 2 - R
if __name__ == "__main__":
    for n, R, z, m in SEEN: print(f"{n:11s} antennas {z:.2f} m, {R:.2f} m away: calculated {depth(R, z):.2f} m, in the scan {m:.2f} m, off {100 * (m - depth(R, z)):+.0f} cm")
    print("largest miss %.1f cm" % max(abs(100 * (m - depth(R, z))) for _, R, z, m in SEEN)); print("upstairs mast, 4.1 m at 22.5 m: %.2f m; both legs over the ground, 3.4 m: %.2f m" % (depth(22.5, 4.1), hypot(22.5, H + 3.4) - 22.5))
