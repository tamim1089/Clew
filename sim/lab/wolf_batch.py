"""Wolf, round 3: rows that a sum or geometry settles. CALCULATED. An idea is killed when it is short by a factor of 5 or more (the line of ROUND3.md point 2, written before the sums)."""
lam, R = 3e8 / 2.4e9, 22.0
def line(row, text, short): print(f"P{row} | {text} | short by a factor of {short:.1f} | {'killed' if short >= 5 else 'passes'}")
line("6.5.16", "noise figure 6 -> 2 dB gives 4 dB, sitting people lack 12 dB", 10 ** ((12 - 4) / 10))
line("6.8.6", "heart echo 20 dB or more under breathing, and breathing from 20 m is already too weak", 10 ** (20 / 10))
lo, hi = 2 * 1.0 * 2.4e9 / 3e8, 2 * 1.0 * 3.2e9 / 3e8
line("6.8.8", f"limbs at 1 m/s give {lo:.0f} to {hi:.0f} Hz, 4 looks a second show 2 Hz", lo / 2)
line("6.8.9", "step length needs the same limb lines", lo / 2)
line("6.8.12", f"height cell from one pole (rows 0.5 m) at {R:.0f} m is {lam * R / (2 * .5):.2f} m, chest and belly are 0.3 m apart", lam * R / (2 * .5) / .3)
line("6.11.10", "straight through, the change left is 36 dB under the shadow", 10 ** (36 / 20))
