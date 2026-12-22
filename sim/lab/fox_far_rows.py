"""Fox: the 20 m numbers behind my rows. CALCULATED. Radar 20 m outside the garden wall, house face 22.1 m, 1 microwatt, receive gain 8 dB, 3.2 GHz.
Outer block 27 dB two ways at a 20 degree look (13.5 one way), each inner block wall 20 dB two ways, noise after adding up 401 tones and 400 places -186 dBm."""
import numpy as np
L = lambda x: 10 * np.log10(x); lam = .094; base = -30 + 8 + 20 * np.log10(lam); n = -186; q = L(25e3)
mirror = lambda R: -30 + 8 + 20 * np.log10(lam / (8 * np.pi * R))
point = lambda R, s: base + L(s) - 3 * L(4 * np.pi) - 4 * L(R)
outer = mirror(22.1) - 6
print(f"level echo of the outer wall {outer:.0f} dBm")
for k in (0, 1, 2, 3):
    far = mirror(33.5) - 6 - 24 - 20 * k
    print(f"far outer wall behind {k} inner walls: {far - n:.0f} dB over noise at 1 uW, {far - n + q:.0f} at 25 mW; against the near outer wall {far - outer:.0f} dB")
for s in (1.0, 0.3, 0.1):
    P = point(27.1, s) - 27
    print(f"person {s} m2, behind the outer wall: {P:.0f} dBm, {P - outer:.0f} dB against the outer wall")
for k in (0, 1, 2):
    P = point(27.1, .3) - 27 - 5 - 20 * k; nn = -174 - L(120) + 10
    print(f"breathing person behind {k} inner walls, 120 s: {P - nn:.0f} dB over noise at 1 uW, {P - nn + q:.0f} at 25 mW")
for walk in (20, 40): print(f"walk {walk} m, wall 27 m off: tilts up to {np.degrees(np.arctan(walk / 2 / 27.1)):.0f} degrees send the echo back onto the walk")
for h in (2.5, 10):
    print(f"antenna {h} m, target 1.5 m high at 27 m: ground bounce arrives {2 * h * 1.5 / 27.1:.2f} m later")
    print(f"  parapet at 7.5 m: {np.hypot(22.1, 7.5 - h):.1f} m slant, inner wall floor corner at {np.hypot(27.1, h):.1f} m")
for h in (8, 10): print(f"antenna {h} m: a ground-floor point deeper than {22.1 * h / (h - 3.5) - 22.1:.0f} m inside is reached through the 3.5 m slab")
print(f"phone at 10 m: -30 dBm against a person echo of {point(27.1, .3) - 27:.0f} dBm: {-30 - (point(27.1, .3) - 27):.0f} dB stronger")
