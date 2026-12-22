"""How much does a screen right behind the antennas take off the copies of the neighbour's house? CALCULATED, scalar Fresnel diffraction, flat walls, one place, no walk sum.
The copy at depth N goes antenna, own wall, past the antennas, neighbour, past the antennas, own wall, antenna. Unfolded: source, 2a, screen, 2h, screen, 2a, receiver (a = antenna to own wall, h = antenna to neighbour). Each pass is 1 minus the part of the wave that the screen covers, so the copy is 1 - P1 - P2 + P1P2, and each term splits into width times height.
The copy at N-a passes the screen once and then arrives from behind, where the screen covers the antenna; only the N copy is counted here.
PREDICTION 13:50, before the first run: 1.2 x 1.2 m takes 10 to 15 dB off in the middle of the band, 0.6 x 0.6 m under 5 dB.
Usage: python sim/lab/screen_behind.py"""
import numpy as np
C = .299792458; N = 241
def one(k, z1, z2, w, off=0.):                       # share of a wave through a strip of width w, source z1 before and receiver z2 behind; 1 = everything
    x = np.linspace(off - w / 2, off + w / 2, N); q = k * (1 / z1 + 1 / z2) / 2
    return np.sqrt(q / np.pi) * np.exp(-1j * np.pi / 4) * np.trapezoid(np.exp(1j * q * x ** 2), x)
def two(k, z1, z2, z3, w, off=0.):                   # through the same strip twice, z2 apart
    x = np.linspace(off - w / 2, off + w / 2, N); d = x[1] - x[0]; g = np.exp(1j * k * x ** 2 / 2 / z1); r = np.exp(1j * k * x ** 2 / 2 / z3)
    m = np.exp(1j * k * (x[:, None] - x[None]) ** 2 / 2 / z2); t = np.full(len(x), d); t[[0, -1]] /= 2
    return ((g * t) @ m @ (r * t)) * k / (2 * np.pi) * np.sqrt((z1 + z2 + z3) / (z1 * z2 * z3)) * np.exp(-1j * np.pi / 2)
def left(f, a, h, wx, wz, ox=0., oz=0.):
    k = 2 * np.pi * f / C; z1, z2, z3 = 2 * a, 2 * h, 2 * a
    p1 = one(k, z1, z2 + z3, wx, ox) * one(k, z1, z2 + z3, wz, oz); p2 = one(k, z1 + z2, z3, wx, ox) * one(k, z1 + z2, z3, wz, oz)
    return 1 - p1 - p2 + two(k, z1, z2, z3, wx, ox) * two(k, z1, z2, z3, wz, oz)
if __name__ == "__main__":
    global_n = N; k = 2 * np.pi * 3 / C                 # checks with fine steps: averaged over the ripple of the edges, a wide strip lets everything through
    N = 4001; print("check, one pass, strips 5 to 6 m:", np.round(abs(np.mean([one(k, 6, 12, w) for w in np.linspace(5, 6, 41)])), 3), "(should be 1)")
    N = 1201; print("check, two passes, strips 5 to 6 m:", np.round(abs(np.mean([two(k, 6, 5, 6, w) for w in np.linspace(5, 6, 9)])), 3), "(should be 1)"); a, b = (N := 241, left(3., 3.29, 2.56, 1.2, 1.2))[1], (N := 1201, left(3., 3.29, 2.56, 1.2, 1.2))[1]; print("check, coarse against fine steps, 1.2 m at 3 GHz:", np.round(20 * np.log10([abs(a), abs(b)]), 2), "dB"); N = global_n
    F = np.linspace(1.6, 4.8, 33); rows = dict(back=(3.29, 2.56), west=(2.24, 3.41), east=(1.83, 2.32))     # G502, a and h in m
    for n, (a, h) in rows.items():
        for wx, wz in ((.5, .5), (.8, .8), (1.2, .8), (1.2, 1.2), (1.6, 1.2), (2., 1.5)):
            v = 20 * np.log10(np.abs([left(f, a, h, wx, wz, .03, .05) for f in F])); b = [v[(F >= p) & (F < q)] for p, q in ((1.6, 2.4), (2.4, 3.2), (3.2, 4.0), (4.0, 4.9))]
            own = 20 * np.log10(np.mean([abs(one(2 * np.pi * f / C, 2 * a, 2 * a, wx) * one(2 * np.pi * f / C, 2 * a, 2 * a, wz)) for f in F])) - 6 - 8
            print(f"{n:5s} screen {wx:.1f} x {wz:.1f} m: copy at N changes by " + " / ".join(f"{10 * np.log10((10 ** (q / 10)).mean()):6.1f}" for q in b) + " dB (1.6 to 2.4 / 3.2 / 4.0 / 4.8 GHz)" + f" | new copy at depth {a:.2f} m: metal {own:.0f} dB, foam that sends back 1 % {own - 20:.0f} dB under the outer wall")
