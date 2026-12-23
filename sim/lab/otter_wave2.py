"""Otter wave 2. CALCULATED: range sidelobes of one flat echo, 401 tones 1.6 to 4.8 GHz, Blackman taper (the taper of crane_far_score.py)."""
import numpy as np
f = np.linspace(1.6e9, 4.8e9, 401); n = 1 << 16; c = 299792458.
P = 20 * np.log10(np.abs(np.fft.fft(np.blackman(len(f)), n)) + 1e-30); P -= P[0]
d = np.arange(n // 2) * c / (2 * n * (f[1] - f[0]))
for a in (0.2, 0.3, 0.6, 1.2):
    print(f"P2.4.19 strongest sidelobe at {a} m or more from the echo, out to 9 m: {P[:n // 2][(d >= a) & (d < 9)].max():.0f} dB")
D, g, top = 22.49, 2.49, 1.96   # G502 west: face distance, garden depth, garden wall height (m)
for h in (2.3, 2.8, 4.1, 4.5, 6.0):
    print(f"P2.5.3 antenna {h} m: garden wall copy reads {np.hypot(D + g, h - top) - D:.2f} m behind the face; blanked strip ends at {g + .25:.2f} m")
