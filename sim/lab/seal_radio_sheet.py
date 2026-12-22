"""Seal: the radio group (22 rows) as hand sums at 22 m. All calculated; assumed inputs are marked."""
import numpy as np
c = 299792458.; f = 2.44e9; lam = c / f; db = lambda x: 10 * np.log10(x)
fs = lambda d, fr=f: 20 * np.log10(4 * np.pi * d * fr / c)
noise = lambda nf, sec: -174 + nf + db(1 / sec)
print(f"noise, NF 8, 120 s: {noise(8, 120):.0f} dBm; NF 2 is 6 dB lower; NF 6 to 2: 4 dB")
print(f"Owl sitting from a 2.8 m pole, 25 mW: 5 dB against about 15 needed, short {15 - 5} dB; with a 4 dB better front end short {15 - 9} dB")
print(f"extra dwell on 25 % of time: at most {db(1.25):.1f} dB")
# router inside as sender against our own 25 mW from 22 m (13 dB house wall and 14 dB garden wall one way, drawn and Owl)
gain = (20 - 14) + 20 * np.log10(27 / 3) + 13 + 14; print(f"router 3 m from the person, 100 mW: {gain:.0f} dB more than our own, {gain - 20:.0f} dB with 1 % air time (assumed)")
# mast 500 m, 60 dBm e.i.r.p. (assumed), 1.8 GHz; person -11 dBsm, 27 m from the listener, one wall in, house and garden wall out, 14 dBi
l18 = c / 1.8e9
p = 60 - db(4 * np.pi * 500**2) - 13 + (-11) - db(4 * np.pi * 27**2) - 27 + 14 + db(l18**2 / (4 * np.pi))
print(f"mast: person echo {p:.0f} dBm, {p - noise(8, 120):.0f} dB over noise in 120 s; cell at 20 MHz {c/2/20e6:.1f} m")
print(f"phones: idle 0.5 packets/s, breathing up to 0.5 per s needs over {2*0.5:.0f} per s")
print(f"converter 12 bit: {74 + db(30e6 / 0.1):.0f} dB noise range in a 0.1 Hz bin against 112 needed")
for lost in (.2, .5): print(f"{100*lost:.0f} % of tones jammed or skipped: {db(1 - lost):.1f} dB")
print(f"two units on the same 23 tones in random order: {100/23:.0f} % of steps collide, {db(1 - 1/23):.1f} dB")
S = lambda p, r: p / (4 * np.pi * r**2)
for p_, r, who in ((.025, 22, "person at the house, 25 mW"), (2.5, 22, "person at the house, 2.5 W permit"), (2.5, .5, "officer 0.5 m in front of the antenna, 2.5 W")):
    print(f"{who}: {S(p_, r):.2g} W/m2, {db(10 / S(p_, r)):.0f} dB under ICNIRP 2020 public level 10 W/m2")
# police handset 1 W at 400 MHz, 2 m from our antenna, no antenna rejection
h = 30 - fs(2, 400e6); print(f"handset at 2 m: {h:.0f} dBm at our input against B210 maximum -15 dBm: {h + 15:.0f} dB over")
# copper pole 1.5 m, 2 cm radius, broadside, as a ruler
rcs = 2 * np.pi / lam * .02 * 1.5**2
e = 14 + 14 + db(lam**2 * rcs / ((4 * np.pi)**3 * 22**4)); print(f"pole: echo {e:.0f} dBm (cylinder {db(rcs):.0f} dBsm), house wall mirror -53, pole {-53 - e:.0f} dB under; over noise {e - noise(8,120):.0f} dB")
