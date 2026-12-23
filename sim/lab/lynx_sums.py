"""Lynx: the seconds-long sums behind the mass rows. CALCULATED, nothing measured.  python -B sim/lab/lynx_sums.py > docs/debate/agents/lynx/sums_out.txt"""
import numpy as np
c = 3e8; db = lambda x: 10 * np.log10(x)
for w in (.35, .5, 1., 2.):          # flat piece w metres wide seen from 22 m at 3 GHz: strip sum of the two-way phase, against an endless wall
    x = np.linspace(-w / 2, w / 2, 20001); v = abs(np.exp(-2j * np.pi * x**2 / (.1 * 22)).sum() * (x[1] - x[0])) / np.sqrt(.1 * 22 / 2); print(f"P4.1.12/15 piece {w} m: {2 * db(v):+.1f} dB against a long wall")
# mast: 60 dBm radiated (assumed), 500 m, 1.8 GHz, 20 MHz; person 0 dBsm less 3, 5 m inside, 12 dB wall each way (assumed); 6 dBi receiver 20 m out; noise figure 6 dB
lam = c / 1.8e9; echo = 60 - db(4 * np.pi * 500**2) - 12 - 3 - db(4 * np.pi * 25**2) - 12 + 6 + db(lam**2 / (4 * np.pi)); direct = 60 - db((4 * np.pi * 500 / lam)**2) + 6
print(f"P3.7.11 echo {echo:.0f} dBm, direct {direct:.0f} dBm ({direct - echo:.0f} dB over), noise in 1/120 Hz {-174 + db(1 / 120) + 6:.0f} dBm, echo to noise {echo - (-174 + db(1 / 120) + 6):.0f} dB, depth cell {c / 2 / 20e6:.1f} m")
for p in (.1, .2): print(f"P3.5.7 random missing share {p}: side lobes {db(p / (1 - p) / 401):.0f} dB under the strongest echo")
print(f"P3.5.9 breathing 5 mm over 2 s: {5 * .01 / 2:.3f} mm in a 10 ms sweep = {4 * np.pi * 5e-3 * .01 / 2 * 3e9 / c:.4f} rad at 3 GHz")
print(f"P3.5.19 8 pairs x 401 tones x 100 us = {8 * 401 * 1e-4:.2f} s")
print(f"P3.10.16 antenna 2.3 against 2.8 m, mark 3.0 m up at 22 m: range differs {100 * (np.hypot(22, .7) - np.hypot(22, .2)):.1f} cm (cell 4.7 cm)")
print(f"P3.6.15 far field of 35 cm at 4.8 GHz starts {2 * .35**2 / (c / 4.8e9):.1f} m; we stand 20 m")
print(f"P3.6.17 echo at 22 m against 1.83 m: {-40 * np.log10(22 / 1.83):.0f} dB, the leak stays")
print(f"P3.5.4 free space echo at fixed antenna gain, 8 against 3 GHz: {-20 * np.log10(8 / 3):.1f} dB; depth cell 1.6-4.8 {100 * c / 2 / 3.2e9:.1f} cm")
print(f"P3.8.5 1 ps jitter at 3 GHz = {2 * np.pi * 3e9 * 1e-12:.3f} rad")
print(f"P3.8.14 tones lost 20 %: {db(.8):+.1f} dB, 50 %: {db(.5):+.1f} dB (found went 0.10 to 0.19 for 8 times the energy, +9 dB)")
print(f"P3.9.9 one hour of 120 s blocks against 120 s, half gain: {db(30) / 2:+.1f} dB; P3.9.13 60 s: {db(.5):+.1f} dB")
print(f"P3.10.3 10 m walk at 1.3 m/s: {10 / 1.3:.0f} s against 120 s listening")
# time reversal with a known wall model = matched filter: both are the sum of H(f) times the conjugate model echo (checked on random numbers)
g = np.random.default_rng(1); H = g.standard_normal((8, 401)) + 1j * g.standard_normal((8, 401)); G = np.exp(1j * g.uniform(0, 6.3, (8, 401)))
mf = (H * G.conj()).sum(); tr = np.fft.ifft((H * G.conj()).sum(0))[0] * 401
print(f"P3.5.20 matched filter minus time reversal focus at t=0: {abs(mf - tr):.1e} (same sum)")
print(f"P3.8.15 two random tone orders meet on 1 of 401 steps = {100 / 401:.2f} % of steps")
