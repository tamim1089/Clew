"""Crow, group 21 SENSES: the two sums behind crow/senses.md, two units 22 m from the house. All calculated, inputs assumed where marked."""
import numpy as np
lam = 3e8 / 3.2e9
# P9.8.11: loudspeaker 120 dB at 1 m (assumed, very large), 20 Hz, on the street. Door 2 m2, 30 kg, free to move (assumed). Block 250 kg/m2, mass law.
p = 20e-6 * 10 ** (120 / 20) * np.sqrt(2) / 22          # Pa peak at the house
R = 20 * np.log10(250 * 20) - 47
for name, pin in (("through block", p * 10 ** (-R / 20)), ("window wide open", p)):
    a = pin * 2 / (30 * (2 * np.pi * 20) ** 2)
    side = 20 * np.log10(2 * np.pi * a / lam)          # one breathing-type sideband under the door echo
    print(f"{name}: wall loss {R:.0f} dB, inside {pin:.3f} Pa, door moves {a*1e6:.2f} um, sideband {side:.0f} dB; door echo must be {13 - side:.0f} dB over noise (13 dB to detect)")
print("we have, inner wall 5 m inside, 1 microwatt, 120 s: 44 dB (19 through the garden wall), FAR.md")
# P9.10.16: distance cell of signals we do not send
for B in (20e6, 80e6, 160e6): print(f"{B/1e6:.0f} MHz: cell {3e8/(2*B):.2f} m")
# P9.10.3: a field that falls r^-3 out and r^-3 back loses amplitude as r^-6, so per tenfold distance:
print(f"electric fish: {20*np.log10(10**6):.0f} dB per tenfold distance in power, radar {10*np.log10(10**4):.0f}")
