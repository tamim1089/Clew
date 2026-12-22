"""Owl's check on Hawk's corner look. A balcony on the neighbour's house and the neighbour's wall make a right angle. Seen by way of our own outer wall it appears inside our house,
at the neighbour's distance and the balcony's height. CALCULATED on Hawk's mirror model (upstairs_image.py, not changed). G502 east, antennas 1 m out, 13 heights from 0.7 to 1.3 m, tilted 25 degrees up.
Usage: python people_owl_ledge.py [balcony underside, m]"""
import os, sys, math
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
import numpy as np
import upstairs_image as U

S = U.scene()
ours = next(s for s in S if s.name == "east"); nb = next(s for s in S if s.name == "next_e")
zc = float(sys.argv[1]) if len(sys.argv) > 1 else 3.3
a, z0, NH, DZ, up, depth = 1.0, 1.0, 13, 0.05, math.radians(25.0), nb.c - ours.c
ledge = U.Sheet("balcony", 2, zc, nb.c - 1.0, nb.c + 1.0, 2.0, 7.0, "rc", tag="slab")   # 1 m out from the neighbour's wall; drawn past it so that the corner is not a free edge
around = [s for s in S if s.tag in ("neighbour", "garden", "ground")] + [ledge]
bore = np.array([math.cos(up), 0, math.sin(up)]); top = np.array([-math.sin(up), 0, math.cos(up)])   # the antennas mirrored in our wall look at the neighbour
zs = z0 + (np.arange(NH) - (NH - 1) / 2) * DZ; taper = np.hanning(NH + 2)[1:-1]; taper = taper / taper.sum()

def echo(y, z):
    tx = np.array([ours.c - a, y - 0.05, z]); rx = np.array([ours.c - a, y + 0.05, z])
    got = U.corner(tx, rx, nb, ledge, around, bore, top, "H", "H", 65.0, 20.0)
    if got is None:
        return np.zeros(len(U.F), complex)
    H = got[1]
    for p in (tx, rx):                                                  # the two reflections on our own wall
        d = np.array([nb.c, y, zc]) - p; t = (ours.c - p[0]) / d[0]; q = p + t * d
        r = U.fresnel(ours.material(q[1], q[2]), abs(d[0]) / np.linalg.norm(d))[0]
        H = H * (np.interp(U.F, U.FQ, r.real) + 1j * np.interp(U.F, U.FQ, r.imag))
    return H

t = np.array([ours.c + a, 4.45, z0]); r = np.array([ours.c + a, 4.55, z0])
Ho, _ = U.echoes(t, r, "east", [ours], [(ours,)], "HH", pitch=-25.0)
ref = abs(U.range_profile(Ho, np.array([2 * a]))[0])
r0 = math.hypot(a + depth, zc - z0); th0 = math.degrees(math.atan2(zc - z0, a + depth))
rr = r0 + np.arange(-0.3, 0.301, 0.025); th = np.radians(th0 + np.arange(-6.0, 6.01, 1.0)); peaks = []; levels = []
for y in (3.5, 4.5, 5.5):
    prof = [np.fft.ifft(echo(y, z) * U.WIN, n=U.NFFT) for z in zs]; B = np.zeros((len(th), len(rr)), complex)
    for i, z in enumerate(zs):
        for j, th_ in enumerate(th):
            q = 2 * (rr - (z - z0) * math.sin(th_)) / U.DL; q0 = np.floor(q).astype(int); f = q - q0
            B[j] += taper[i] * ((1 - f) * prof[i][q0] + f * prof[i][q0 + 1]) * np.exp(2j * np.pi * U.F[0] * q * U.DL / U.C0)
    j, k = np.unravel_index(np.argmax(np.abs(B)), B.shape); peaks.append((rr[k], math.degrees(th[j]))); levels.append(np.abs(B[j, k]) * (a + depth) / a)
rg, tg = np.median(np.array(peaks), axis=0); x = rg * math.cos(math.radians(tg)) - a; h = z0 + rg * math.sin(math.radians(tg))
print(f"balcony at {zc} m on the neighbour {depth:.2f} m away: {20 * math.log10(np.median(levels) / ref + 1e-12):.0f} dB against our outer wall; it reads as a corner {x:.2f} m inside our house, {h:.2f} m high")
