"""Raven: what stands behind the two men comes back with the same delay as the inside of the villa. Calculated, nothing traced.
Levels are against the house wall's echo at 22.5 m. Inner wall echo: -20, -21, -22 dB at 2, 5, 8 m inside (material part taken from the 1.0 m simulations), weak ones 10 dB lower. FB = front to back of one antenna, counted twice."""
import numpy as np
R0, G = 22.49, .1; L = lambda v: 10 * np.log10(v); inner = {2: -20, 5: -21, 8: -22}
print("copy of a house behind, dB above (+) or below (-) the inner wall at 2 / 5 / 8 m; block face | coated glass or metal face (+10)")
for fb in (15, 20, 25, 30):
    v = [-20 * np.log10((R0 + d) / R0) - 2 * fb - inner[d] for d in (2, 5, 8)]
    print(f"  FB {fb} dB: " + " / ".join(f"{q:+.0f}" for q in v) + "   |   " + " / ".join(f"{q + 10:+.0f}" for q in v))
print("things standing in the street behind, straight behind the man, before front to back:")
for n, s in (("car 10 m2", 10.), ("car door square on 100 m2", 100.), ("lamp post 20 m2", 20.)):
    print(f"  {n:26s}" + " ".join(f"at {b} m {L(s * R0 ** 2 / (np.pi * b ** 4 * G)):+.0f}" for b in (10, 24.5, 30.5)))
# walks: a flat copy behind, focused as if it were in front; spacing 4 cm along the walk, 0.5 m coherent panel as in the focusing
f = np.linspace(1.6e9, 4.8e9, 401); c = 299792458.; x = np.arange(0, 15, .04); n = 8192; d = np.arange(n) * c / (2 * n * (f[1] - f[0])); b = 5.
def profile(off, sel): return np.fft.ifft((np.exp(-4j * np.pi * np.outer(b - 2 * off[sel], f) / c)).mean(0) * np.hanning(len(f)), n)
def level(off): return np.median([np.abs(profile(off, (x >= a) & (x < a + .5))).max() for a in np.arange(0, 14.5, .5)])
ref = level(0 * x); tri = lambda amp, per: amp * (2 * np.abs(2 * ((x / per) % 1) - 1) - 1)
print("walk that bends (known positions), copy level against a straight walk:")
for name, off in (("slant 0.5 m over 15 m", .5 * x / 15), ("slant 1.5 m over 15 m", 1.5 * x / 15), ("slant 3 m over 15 m", 3 * x / 15), ("arc bow 1.5 m", 1.5 * 4 * (x / 15) * (1 - x / 15)), ("weave 0.1 m each 2 m", tri(.1, 2)), ("weave 0.3 m each 2 m", tri(.3, 2))):
    print(f"  {name:24s} {20 * np.log10(level(off) / ref):+.0f} dB")
print("two walks at distances apart by D, true walls line up, the copy moves 2 D:")
for D in (.05, .1, .25, .5, 1.):
    p, q = profile(0 * x, x < .5), profile(0 * x + D, x < .5); both = np.minimum(np.abs(p), np.abs(q)).max(); add = np.abs((p + q) / 2).max()
    print(f"  D {D:4.2f} m: keep what both see {20 * np.log10(both / np.abs(p).max()):+.0f} dB, add them up {20 * np.log10(add / np.abs(p).max()):+.0f} dB")
