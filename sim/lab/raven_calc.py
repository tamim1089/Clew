"""Raven, P2.8, P3.2, P3.3, P3.4: desk numbers (calculated, no scan, nothing measured)."""
import numpy as np
C = 299792458.
print("phase per mm, two way (deg):", {f: round(720e-3 / (C / f * 1) * 1, 2) for f in (2.44e9, 3.2e9, 4.8e9)})
for f in (2.44e9, 3.2e9, 4.8e9):
    l = C / f * 1e3
    print(f"{f/1e9} GHz: position rms for 1 dB focus loss {0.48*l/(4*np.pi):.1f} mm; to cancel an echo by 20/40 dB {0.1*l/(4*np.pi):.2f}/{0.01*l/(4*np.pi):.3f} mm")
# wall echo as ruler: thermal limit, 1 uW per tone, 401 tones x 32 pairs, 8 senders in turn
kT, NF, P, G = 4.0e-21, 10 ** .6, 1e-6, 10 ** .6
for t in (.25, 120.):
    sig2 = kT * NF / (t / (401 * 8) * P * G); snr = 10 ** (-54 / 10) / sig2 * 401 * 32
    print(f"ruler over {t} s: wall echo/noise {10*np.log10(snr):.0f} dB, thermal depth error {C/3.2e9/(4*np.pi)/np.sqrt(2*snr)*1e6:.3f} um")
# 4 m aluminium pole, 50 mm x 2 mm, 2 kg box, wind 5 m/s
E, L, D, d = 70e9, 4., .05, .046; I = np.pi / 64 * (D ** 4 - d ** 4); q = .5 * 1.2 * 25 * 1.2
Fp, Fb = q * D * L, q * .1
print(f"pole: tip {1e3*(Fb*L**3/(3*E*I)+Fp*L**3/(8*E*I)):.0f} mm, own frequency {np.sqrt(3*E*I/L**3/(2+.24*3.3))/2/np.pi:.1f} Hz")
print("tilt 1 degree at 4 m moves the box", round(4000 * np.pi / 180), "mm")
# down-looking through the facade: deepest ground floor point whose ray enters below 3.2 m
for h in (4., 6.):
    for a in (1., 3.):
        for z in (.5, 1.1):
            r = (3.2 - z) / (h - z); dmax = a * r / (1 - r) if r < 1 else 99
            print(f"antenna {h} m, {a} m out, target {z} m high: enters below the slab only up to {dmax:.1f} m inside")
# level path through a window (sill 1.0, head 2.2): antenna height needed to see height z at depth d through it
for a in (1.,):
    for z, dd in ((.6, 2.), (.6, 4.), (1.0, 3.)):
        lo, hi = [z + (zz - z) * (a + dd) / dd for zz in (1.0, 2.2)]
        print(f"target {z} m high {dd} m in: window path needs antenna {lo:.1f} to {hi:.1f} m")
print(f"3.2 GHz: position rms to cancel an echo by 15 dB {299792458 / 3.2e9 / (4 * np.pi) * 10 ** (-15 / 20) * 1e3:.2f} mm")
