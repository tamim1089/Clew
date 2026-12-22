"""Fox: furniture echo from 20 m outside the garden wall, by hand (radar equation). CALCULATED, nothing simulated.
EIRP 1 microwatt, receive gain 8 dB, 3.2 GHz, noise -134 dBm a tone in 1 kHz, 401 tones and 400 places add 52 dB.
House face 22.1 m, piece 5 m inside it. Outer block 25 dB two ways; garden wall 2.0 m at 20 m, 25 dB two ways where it stands in the line.
Flat face: a mirror only if it reaches the antenna's height; else it answers by its corner with the floor:
strip used = min(face height, free floor x tan(depression)), seen twice: cross-section 4 pi (width x 2 x strip)^2 / lambda^2."""
import numpy as np
L = lambda x: 10 * np.log10(x); lam = .094; R = 27.1; F = 22.1
noise = -134 - L(401) - L(400)
base = -30 + 8 + 2 * L(lam) - 3 * L(4 * np.pi) - 4 * L(R) - 25
outer = -30 + 8 + 2 * L(lam / (4 * np.pi * 2 * F)) - 6
print(f"noise after adding up {noise:.0f} dBm; outer wall echo {outer:.0f} dBm; 1.0 m rule keeps spots within 40 dB of the outer wall: {outer - 40:.0f} dBm")
pieces = [("bed", 2.0, .5, -10, 1.0), ("sofa", 2.0, .8, -10, 1.0), ("table (4 metal legs 5 cm)", .2, .75, 0, 1.0), ("wardrobe, wood", 1.0, 2.2, -10, 1.0),
          ("fridge", .9, 1.8, 0, 1.0), ("metal shelf, open (half solid)", .5, 1.8, 0, 1.0)]
print(f"{'piece':32s} | antenna 2.5 m: echo dBm, over noise, against outer wall | antenna 5.25 m: same")
for n, w, h, refl, free in pieces:
    row = []
    for ha in (2.5, 5.25):
        th = np.arctan(ha / R); strip = min(h, free * np.tan(th)); A = w * 2 * strip
        P = base + L(4 * np.pi * A ** 2 / lam ** 2) + refl - 3
        blocked = ha - (ha - 0.1) * 20 / R < 2.0          # the line to the foot of the piece, at the garden wall
        P -= 25 if blocked else 0
        row.append(f"{P:6.0f} {P - noise:5.0f} {P - outer:5.0f}{' (through garden wall)' if blocked else ''}")
    print(f"{n:32s} | " + " | ".join(row))
for ha in (2.3, 2.8, 4.5, 6.0):
    print(f"antenna {ha} m: lowest height seen 27 m off without the garden wall in the line: {max(0, ha - (ha - 2.0) * R / 20):.2f} m")
