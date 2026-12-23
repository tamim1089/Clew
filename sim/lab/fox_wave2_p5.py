"""Fox wave 2: can the two faces of a thin wood leaf be read as two peaks? CALCULATED: flat slab, permittivity 2.0, straight on, 1.6 to 4.8 GHz, 401 tones, no noise, no frame, no clutter."""
import numpy as np
c = 299792458.; F = np.linspace(1.6e9, 4.8e9, 401); er = 2.0; r = (1 - er ** .5) / (1 + er ** .5)
x = np.arange(16384) / 16384 / (F[1] - F[0]) * c / 2
for name, win in (("Hann window", np.hanning(401)), ("no window", np.ones(401))):
    for d in (.02, .03, .04, .05, .06):
        q = np.exp(-4j * np.pi * F / c * er ** .5 * d); R = r * (1 - q) / (1 - r * r * q)
        h = np.fft.ifft(R * win, 16384); a = np.abs(np.roll(h, 800)); y = np.arange(-800, len(h) - 800) * (x[1] - x[0]); m = (y > -.15) & (y < .20); a, y = a[m], y[m]
        p = np.flatnonzero((a[1:-1] > a[:-2]) & (a[1:-1] >= a[2:]) & (a[1:-1] > .5 * a.max())) + 1
        print(f"{name}: leaf {d * 100:.0f} cm, true spacing in radar depth {100 * er ** .5 * d:.1f} cm, strong peaks at {[round(float(100 * v), 1) for v in y[p]]} cm, spacing {100 * (y[p][-1] - y[p][0]):.1f} cm" if len(p) else f"{name}: {d}: none")
