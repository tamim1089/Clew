"""Numbers behind Heron's 20 m rows (calculated). House face 22.1 m from the radar, house 10.8 m deep, gaps of G503."""
import math
face, deep, gap_back, gap_front = 22.1, 10.8, 2.42, 2.39
dB = lambda x: 10 * math.log10(x)
rep = 3e8 / 2 / 8e6                                     # range at which 8 MHz tone steps repeat
neighbour = face + deep + gap_back + 4.15               # neighbour's face, 4.15 m behind the garden wall
print(f"8 MHz steps repeat every {rep:.2f} m; neighbour face at {neighbour:.1f} m lands at {neighbour % rep:.1f} m; "
      f"anything {face + rep:.1f} to {face + deep + rep:.1f} m away lands inside our house; at 4 MHz steps from {face + 2 * rep:.1f} m")
print(f"generic wideband, -85 dBm/MHz over 1.6 to 2.7 GHz: {-85 + dB(1100):.1f} dBm in all, against -30 dBm for 1 microwatt")
S = 10 ** ((14 + 8 - 30) / 10) / (4 * math.pi * face ** 2)
print(f"25 mW with 8 dBi at {face} m: {S:.1e} W/m2, {math.sqrt(377 * S):.2f} V/m")
for f in (2.4e9, 3.2e9):
    lam = 3e8 / f
    print(f"{f / 1e9} GHz: 1 cm of pole sway turns the phase {720 * .01 / lam:.0f} deg, a 5 mm breath {720 * .005 / lam:.0f} deg")
print(f"men on opposite sides, 20 m outside the garden wall: {deep + gap_front + gap_back + 40:.0f} to {15 + 2.26 + 2.62 + 40:.0f} m apart; depth cell {3e8 / 2 / 3.2e9 * 100:.1f} cm")
