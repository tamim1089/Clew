"""How deep is the dip of an open doorway in the low rows when the wall over the door makes a corner with the ceiling, and the wall beside it with ceiling and floor? Calculated: upright strip of wall, height summed in 2.5 mm steps, wave there and back each straight, over the ceiling and over the floor; wave upright; band 1.6 to 4.8 GHz; read at the wall's own depth as the frozen solver does. No clutter, no jamb echo, doorway taken as wide."""
import numpy as np
C0 = 299792458.; f = np.linspace(1.6e9, 4.8e9, 161); w = np.hanning(161); k = 2 * np.pi * f / C0; ROWS = ((.35, .35), (.35, .65), (.65, .65), (1.5, 1.5), (1.5, 1.8), (1.8, 1.8)); DOOR = 2.1
FL = 5.24 - 1j * (.0462 * (f / 1e9) ** .7822) / (2 * np.pi * f * 8.854e-12); GY = 2.73 - 1j * (.0085 * (f / 1e9) ** .9395) / (2 * np.pi * f * 8.854e-12)
def floor(s): c2 = 1 - s * s; q = np.sqrt(FL - c2[:, None]); return (FL * s[:, None] - q) / (FL * s[:, None] + q)
def board(s, t=.0125): c2 = 1 - s * s; q = np.sqrt(GY - c2[:, None]); g = (GY * s[:, None] - q) / (GY * s[:, None] + q); p = np.exp(-2j * k * q * t); return g * (1 - p) / (1 - g * g * p)
def level(R, C, on, ceil=1, flo=1):
    """Six low rows added in step; on(z) = strength of the wall at height z."""
    z = np.arange(.00125, C, .0025); tot = 0
    def G(h):
        out = np.exp(-1j * k * (np.hypot(R, z - h) - R)[:, None])
        for hit, far, gam in ((ceil, 2 * C - z - h, board), (flo, z + h, floor)):
            if hit: r = np.hypot(R, far); out = out + gam(far / r) * np.exp(-1j * k * (r - R)[:, None])
        return out
    for a, b in ROWS: tot = tot + ((G(a) * G(b) * on(z)[:, None]).sum(0) * np.sqrt(k) * w).sum()
    return abs(tot)
if __name__ == "__main__":
    wall = lambda z: np.ones(len(z)); hole = lambda z: (z > DOOR) * 1.; leaf = lambda z: np.where(z > DOOR, 1., np.where(z > .01, .56, 0.)); dB = lambda a, b: 20 * np.log10(a / b)
    print("inside against beside, dB; antenna to wall 4, 6, 8, 10, 12 m")
    for n, c, g in (("no ceiling, no floor", 0, 0), ("floor only", 0, 1), ("ceiling and floor", 1, 1)):
        for C in (2.69, 2.80, 2.90): print(f"{n:22s} ceiling {C}: open", [round(dB(level(R, C, hole, c, g), level(R, C, wall, c, g)), 1) for R in (4, 6, 8, 10, 12)], "shut (leaf -5 dB)", [round(dB(level(R, C, leaf, c, g), level(R, C, wall, c, g)), 1) for R in (4, 6, 8, 10, 12)], flush=True)
