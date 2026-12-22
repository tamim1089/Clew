"""Seal: how much of the 112 dB does range filtering give free? 34 tones 2.5 MHz apart at 2.4 GHz (lynx/radio.md). Calculated.
A static echo's slow wobble that is the same on every tone stays at that echo's range; a wobble that differs tone by tone (retuning) spreads everywhere."""
import numpy as np
from scipy.signal.windows import chebwin
import sys
c = 299792458.; df = float(sys.argv[2]) * 1e6 if len(sys.argv) > 2 else 2.5e6; N = int(sys.argv[1]) if len(sys.argv) > 1 else 34; f = np.arange(N) * df
print(f"-- {N} tones, {N * df / 1e6:.1f} MHz")
rng = np.random.default_rng(1)
for side in (90, 120):
    w = chebwin(N, side); w /= w.sum()
    for name, d in (("antenna leak 0 m", 0.), ("leak through cables 1.5 m", 1.5), ("garden wall 20 m", 20.), ("house face 22.1 m", 22.1)):
        r = 20 * np.log10(abs(np.sum(w * np.exp(-2j * np.pi * f * 2 * (d - 27.1) / c))))
        print(f"window {side} dB: {name:26s} reaches the person's range (27.1 m) at {r:6.1f} dB")
    print(f"window {side} dB: wobble independent on each tone, reaches at {10 * np.log10(np.sum(w ** 2)):6.1f} dB")
print(f"repeat distance at {df/1e6} MHz:", c / (2 * df), "m; range cell", round(c / (2 * N * df), 2), "m")
