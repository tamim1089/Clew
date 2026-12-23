"""Otter: the numbers in the rows rewritten after the GEM1 judging. CALCULATED (P1.6.9 reads stored simulated scans)."""
import numpy as np
L = lambda x: 10 * np.log10(x); c = 299792458.
for s in ("front", "west"):
    H = np.load(f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz")["H_hollow"]; m, n = H.shape; sv = np.linalg.svd(H, compute_uv=False); e = 10 ** ((-134 + 30 - 6) / 20) * (m**.5 + n**.5)
    print(f"P1.6.9 {s}: {(sv > e).sum()} of {min(m, n)} over the noise edge with 6 dBi, {(sv > 10 * e).sum()} over 10 times")
F = np.linspace(1.6e9, 4.8e9, 401); k = 5.24**.5; r = (1 - k) / (1 + k); q = np.exp(-2j * np.pi * F / c * k * .10); a = np.abs(r * (1 - q * q) / (1 - r * r * q * q))**2
print(f"P1.1.16 repeat against first echo, 10 cm lossless wall: {-L((a**3).mean() / a.mean()):.1f} dB + spread {L(26.1 / 22.1) + 0.5:.1f}")
for h in (2.3, 10.0):
    d, one, two = [np.hypot(22.08, 7.5 - h) - 22.08, 0, np.hypot(22.08, 7.5 + h) - 22.08]; print(f"P1.4.9 from {h} m: direct {d:.2f} m deep, one ground leg {(d + two) / 2:.2f}, two {two:.2f}")
rep = c / (2 * 8e6); print(f"P1.4.8 8 MHz folds: {22.08 - rep:.1f} to {37.08 - rep:.1f} and {22.08 + rep:.1f} to {37.08 + rep:.1f} m | P11.8.6 4 MHz first fold from {22.08 + 2 * rep:.1f} m")
wall = -30 + 8 + 20 * np.log10(.094 / (8 * np.pi * 22.1))
for places in (400, 66): print(f"P1.4.16 {places} places added: noise {-134 - L(401) - L(places):.0f} dBm, outer wall {wall:.0f} dBm, margin {wall - (-134 - L(401) - L(places)):.0f} dB")
print(f"P4.11.1 10 cm stops against 2.5 cm: -{L(4):.0f} dB: 44 -> {44 - L(4):.0f}, 19 -> {19 - L(4):.0f} dB")
print(f"P10.2.17 lower 95 % bound with 249 of 249: {0.05 ** (1 / 249):.3f}; doors needed for 0.99: {np.log(.05) / np.log(.99):.0f}")
print(f"P10.7.20 40 villas x 4 sides: at 2 min {40 * 4 * 2 / 60:.1f} h, at 21 min {40 * 4 * 21 / 60:.0f} h")
print(f"P9.2.6 range cell at 1 MHz: {c / 2e6:.0f} m")
