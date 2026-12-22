"""Crow: two hand budgets for far-field rows, each control swept. Free space, calculated, nothing traced.
1) Passive repeater (antenna, cable, antenna) standing outside: its path to the house against our own direct path.
2) Depth cell c/2B of a phone's Wi-Fi or mobile signal against our sweep."""
import numpy as np
lam = 3e8 / 2.4e9
print("repeater: dB under the direct echo when only one of the two trips goes by the repeater (double it if both do), same distance to the house, cable loss 0")
for gdb in (2, 6, 9, 15):
    G = 10 ** (gdb / 10)
    print(f"  antennas {gdb:2d} dBi:", "  ".join(f"radar-repeater {d:2d} m: {10*np.log10((G*lam/(4*np.pi*d))**2):6.1f}" for d in (2, 5, 10, 20)))
print("depth cell (m) = c/2B")
for name, B in (("Wi-Fi 20 MHz", 20e6), ("Wi-Fi 80 MHz", 80e6), ("Wi-Fi 160 MHz", 160e6), ("our sweep 1.6 to 4.8 GHz", 3.2e9)):
    print(f"  {name:26s} {3e8/(2*B):6.2f}")
print("phone heard from outside: margin dB over noise (20 MHz, noise figure 7 dB, so -94 dBm), 2.4 GHz, 15 dB a wall (top of the 8.3 to 15 dB block range), 0 dBi both ends")
for p in (0, 10, 20):
    for w in (1, 2, 4):
        print(f"  sends {p:2d} dBm, {w} walls:", "  ".join(f"{d:2d} m {p+20*np.log10(lam/(4*np.pi*d))-15*w+94:5.0f}" for d in (10, 20, 40)))
