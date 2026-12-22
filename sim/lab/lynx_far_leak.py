"""What must the receiver do to hear the person, after each thing that lowers the leak? (lynx) Calculated only.
Levels from lynx_far_radio.py (2.45 GHz, 14 dBm e.i.r.p., walls 25 dB two ways each): leak -29 dBm with 35 dB antenna isolation."""
import numpy as np
lam = .122; L = lambda x: 10 * np.log10(x)
friis = lambda d: 20 * np.log10(4 * np.pi * d / lam)
def knife(h, d1, d2): v = h * np.sqrt(2 / lam * (d1 + d2) / (d1 * d2)); return 6.9 + 20 * np.log10(np.sqrt((v - .1) ** 2 + 1) + v - .1)
print("antenna isolation, both seen at 0 dBi sideways:", " ".join(f"{d} m {friis(d):.0f} dB" for d in (.3, 1, 3, 10)))
print(f"screen 0.3 m above the line, half way, antennas 1 m apart: {knife(.3, .5, .5):.0f} dB more")
P = 6                                                   # dBm at the transmit port
for name, person, wall in (("pole 2.8 m", -141, -52), ("6 m", -119, -53)):
    for what, iso in (("as assumed, 35 dB", 35), ("1 m apart", friis(1)), ("1 m and screen", friis(1) + knife(.3, .5, .5)), ("other unit 10 m away", friis(10))):
        leak = P - iso; big = max(leak, wall)
        print(f"{name:10s} {what:22s} leak {leak:4.0f} dBm, biggest {big:4.0f}: receiver must hear {big - person:3.0f} dB down; with a 42 dB canceller on all still signals {big - 42 - person:3.0f} dB")
print("noise in 0.1 Hz (10 s) under a -29 dBm signal: thermal", f"{-29 - (-166 - 10):.0f} dB; 12-bit converter, 65 dB over 30 MHz: {65 + L(30e6 / .1):.0f} dB")
print("flicker needed at 0.3 Hz for 10 dB margin, dBc/Hz:", " ".join(f"{need} dB down -> {-(need + 10) + 10:.0f}" for need in (112, 88, 66, 46)))
print("amplifier flicker, Boudot and Rubiola table 1, -105 to -141.5 dBc/Hz at 1 Hz; at 0.3 Hz (1/f, +5 dB): -100 to -136")
