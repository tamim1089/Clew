"""Panel tilted up: how far does the copy of the outer wall drop, and what does it cost? CALCULATED: flat wall, metal plate 45 x 40 cm summed point by point, antennas on the plate at +-15 cm from its middle (rows 2.0 / 2.3 m and 2.9 / 3.2 m), image antennas behind the wall.
The tilt acts only on the height direction, so the width cancels against the untilted plate. Gain loss: beam 12 (tilt / 65)^2 dB each way. Usage: python own_body_tilt.py"""
import numpy as np
C = .299792458; F = np.linspace(1.6, 4.8, 65); PAIRS = ((-.15, -.15), (-.15, .15), (.15, .15)); BANDS = ((1.6, 2.4), (2.4, 3.2), (3.2, 4.), (4., 4.81))
def height(a, tilt, z1, z2, h=.40, n=401):
    u = np.linspace(-h / 2, h / 2, n); t = np.radians(tilt); y, z = u * np.sin(t), u * np.cos(t); y = y - 0.; w = np.full(n, h / (n - 1)); w[[0, -1]] /= 2
    y1, y2 = z1 * np.sin(t), z2 * np.sin(t); r = np.hypot(2 * a + y + y1, z - z1 * np.cos(t)) + np.hypot(2 * a + y + y2, z - z2 * np.cos(t)) - 4 * a
    return np.array([(w * np.exp(-2j * np.pi * f / C * r)).sum() for f in F])
db = lambda q: 10 * np.log10(np.mean(np.abs(q) ** 2, -1))
if __name__ == "__main__":
    sides = dict(G501_west=1.76, G501_east=1.98, G501_back=2.79, G502_front=1.57, G502_east=1.83, G502_west=2.24, G502_back=3.29)
    for t in (5, 10, 15, 20):
        print(f"tilt {t} degrees up: gain loss both ways {24 * (t / 65) ** 2:.2f} dB. Drop of the copy in dB, whole band / its four parts (mean of the three height pairs) / weakest pair")
        for n, a in sides.items():
            A = np.array([height(a, 0, *p) for p in PAIRS]); B = np.array([height(a, t, *p) for p in PAIRS]); g = lambda q, m: 10 * np.log10((abs(q[:, m]) ** 2).mean()); every = F > 0
            print(f"   {n:10s} a {a:.2f}: {g(A, every) - g(B, every):5.1f} / " + " ".join(f"{g(A, m) - g(B, m):5.1f}" for m in [(F >= p) & (F < q) for p, q in BANDS]) + f" / {min(db(A) - db(B)):5.1f}" + f" | thrown wave meets the wall {a * np.tan(np.radians(2 * t)):.2f} m higher, a corner there gives a line at depth {a / np.cos(np.radians(2 * t)):.2f} m")
    print("Return from a downward facing ledge (depth w out of the wall) exactly at that height, dB against the untilted copy, ledge reflects half the wave (-6 dB), both directions added:")
    for t in (5, 10, 15):
        print(f"   tilt {t}: " + ", ".join(f"ledge {w * 100:.0f} cm {min(0, db(np.minimum(1, 2 * w * np.sin(np.radians(2 * t)) / np.sqrt(C / F * a / np.cos(np.radians(2 * t)) / 2)))) :.1f} dB" for w in (.1, .3, .6) for a in (2.24,)))
