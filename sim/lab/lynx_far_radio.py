"""Link budget for a radio 20 m outside a garden wall (lynx). Calculated, nothing simulated or measured. All losses are two-way dB.
Assumed: house outer block 25, garden wall gone through 25, inner wall reflects -10, flat wall face -8, person 0.3 m2, breathing share -5,
antenna leakage 35 dB under transmit power. Over the wall: single knife edge (ITU-R P.526 approximation)."""
import numpy as np
L = lambda x: 10 * np.log10(x); c = .299792458; G1, HW, R1, R = 20., 2.0, 22.1, 27.1
def knife(h_ant, h_t, f):                       # one-way loss over the garden wall, target height h_t at distance R
    lam = c / f; h = HW - (h_ant + (h_t - h_ant) * G1 / R); v = h * np.sqrt(2 / lam * R / (G1 * (R - G1)))
    return 0. if v <= -.78 else 6.9 + 20 * np.log10(np.sqrt((v - .1) ** 2 + 1) + v - .1)
print("one-way loss over a 2.0 m wall to a chest 1.0 m high, 5 m inside, dB (vs about 12.5 going through it)")
for h in (1.5, 2.8, 4, 6): print(f"  antenna {h} m:", " ".join(f"{f} GHz {knife(h, 1.0, f):4.1f}" for f in (1.5, 2.45, 4.8)))
for name, f, eirp, G in (("2.45 GHz, 25 mW e.i.r.p. (legal level)", 2.45, 14, 14), ("1.5 GHz, 20 dBm e.i.r.p. (needs permit)", 1.5, 20, 9), ("3.2 GHz, 1 uW", 3.2, -30, 8)):
    lam = c / f; print(name, f"receive gain {G} dBi")
    for h in (2.8, 6):
        wall = min(2 * knife(h, 1.0, f), 25)
        pr = eirp + G + 20 * np.log10(lam) + L(.3) - 30 * np.log10(4 * np.pi) - 40 * np.log10(R) - 25 - 5 - wall
        face = eirp + G + 20 * np.log10(lam / (4 * np.pi * 2 * (G1 if h < 3 else R1))) - 8
        leak = eirp - 8 - 35
        inner = eirp + G + 20 * np.log10(lam / (4 * np.pi * 2 * R)) - 25 - 10 - min(2 * knife(h, 1.3, f), 25)
        print(f"  antenna {h} m: person {pr:.0f} dBm; loudest wall face {face:.0f}, leakage {leak:.0f}; wall over person {face - pr:.0f} dB, leakage over person {leak - pr:.0f} dB; inner wall {inner:.0f} dBm")
        for rx, n0 in (("SDR, NF 8 dB", -166), ("VNA, -115 dBm/Hz", -115), ("VNA + 30 dB amplifier", -145)):
            print(f"      {rx:22s} person SNR 10 s {pr - (n0 - 10):4.0f} dB, 120 s {pr - (n0 - L(120)):4.0f} dB | inner wall, 1 s of sweeping {inner - n0:4.0f} dB")
