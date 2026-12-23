"""Seal: hand sums that close open rows (second round, 2026-12-22). All calculated; inputs marked assumed where they are."""
import numpy as np
db = lambda p: 10 * np.log10(p); C = 299792458.
# P8.7.4 dry and damp dust in air, small grains (Rayleigh absorption); grain density 2600 kg/m3; eps assumed
for eps in (5 - .25j, 10 - 2j):
    for g in (.1, 1., 10.):
        k = 6 * np.pi * (g * 1e-3 / 2600) / (C / 4.8e9) * -((eps - 1) / (eps + 2)).imag
        print(f"dust eps {eps} {g} g/m3: {k * 4.343 * 20:.5f} dB over 10 m and back")
# P8.9.15 delays rounded to single precision, error of one echo against itself
rng = np.random.default_rng(1)
for ns in (20, 50, 100, 200):
    t = ns * 1e-9 * (1 + .1 * rng.random(100000)); d = t.astype(np.float32).astype(float) - t
    print(f"float32 delay {ns} ns: error {db(np.mean(abs(np.exp(-2j * np.pi * 4.8e9 * d) - 1) ** 2)):.0f} dB")
# links through block to a person: one wall 13 dB each way (bat rows), person 0.5 m2 at 4 m
body = db(.5 / (4 * np.pi * 16)); W = 13
for name, B in (("phone mast 20 MHz", 20e6), ("TV 8 MHz", 8e6), ("DAB 1.5 MHz", 1.536e6), ("GPS 1.023 MHz", 1.023e6)):
    print(f"{name}: distance cell {C / (2 * B):.0f} m")
mast = -60 - 2 * W + body; print(f"mast: echo {mast:.0f} dBm, 1 s gain: {mast - (-174 + 7):.0f} dB over noise, {-60 - mast:.0f} dB under the direct signal (mast level -60 dBm assumed)")
gps = -128.5 - 2 * W + body; side = db((4 * np.pi * .005 / .19 / 2) ** 2)
print(f"GPS: echo {gps:.0f} dBm, breathing line in 120 s with a 0 dBi antenna {gps + side - (-174 + 3 + db(1 / 120)):.0f} dB over noise, {-128.5 - gps:.0f} dB under direct")
# satellite internet at 11 GHz: flux -146 dBW/m2/4 kHz (assumed), 240 MHz, 0.05 m2 receiver; in through a 20 cm roof slab, out through one wall
a = 1636 * .0462 * 11 ** .7822 / 5.24 ** .5; flux = -146 + db(240e6 / 4e3); roof = a * .2; wall = a * .068
echo = flux - roof + body - wall + db(.05) + 30; direct = flux + db(.05) + 30
print(f"satellite internet: roof {roof:.0f} dB, wall {wall:.0f} dB, echo {echo:.0f} dBm, {direct - echo:.0f} dB under direct")
# sound: mass law R = 20 log10(m f) - 47, block wall 250 kg/m2 (assumed)
for f in (125, 500, 1000):
    R = 20 * np.log10(250 * f) - 47; print(f"wall {f} Hz: {R:.0f} dB; 60 dB speech arrives at {60 - R:.0f} dB; echo in and out {2 * R:.0f} dB under")
# induction coil of 0.3 m: two-way fall against touching
for r in (.3, 1.0, 1.3):
    print(f"coil at {r} m: {2 * 20 * np.log10((.15 ** 2 / (.15 ** 2 + r ** 2)) ** 1.5):.0f} dB")
print(f"50 Hz skin depth in tissue 0.5 S/m: {np.sqrt(2 / (2 * np.pi * 50 * 4e-7 * np.pi * .5)):.0f} m")
# P9.4.10 two rooms 8 K apart with 5 cm foam outside (same model as seal_senses.py part 9)
import scipy.sparse as sp, scipy.sparse.linalg as sl
def step(foam):
    h = .01; nx = 160; nf = int(round(foam / h)); ny = nf + 60; k = np.zeros((ny, nx)); k[:nf] = .035; k[nf:nf + 20] = 1.0; k[nf + 20:, 70:90] = 1.0
    s = k > 0; idx = -np.ones(k.shape, int); idx[s] = np.arange(s.sum()); R, Cc, V = [], [], []; b = np.zeros(s.sum())
    for y in range(ny):
        for x in range(nx):
            if not s[y, x]: continue
            i = idx[y, x]; d = 0.
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < ny and 0 <= xx < nx and s[yy, xx]:
                    g = 2 / (1 / k[y, x] + 1 / k[yy, xx]); R.append(i); Cc.append(idx[yy, xx]); V.append(-g); d += g
                elif yy < 0: d += 1 / (1 / (15 * h) + 1 / (2 * k[y, x]))
                elif 0 <= xx < nx: g = 1 / (1 / (8 * h) + 1 / (2 * k[y, x])); d += g; b[i] += g * (-10 if x < nx // 2 else -2)
            R.append(i); Cc.append(i); V.append(d)
    T = sl.spsolve(sp.csr_matrix((V, (R, Cc))), b); o = T[idx[0]] / (1 / 15 + h / 2 / k[0]) / 15; return abs(o[-5] - o[5])
for foam in (0, .02, .05, .10): print(f"rooms 8 K apart, foam {foam * 100:.0f} cm: outer face step {step(foam):.2f} K")

# 20 m stand (radar about 20 m out, far wall up to 37 m); added 23 Dec for the second-key rows
for ns in (250,):
    t = ns * 1e-9 * (1 + .1 * np.random.default_rng(1).random(100000)); d = t.astype(np.float32).astype(float) - t
    print(f"20 m: float32 delay {ns} ns: error {db(np.mean(abs(np.exp(-2j * np.pi * 4.8e9 * d) - 1) ** 2)):.0f} dB")
print("20 m: dust 10 g/m3 over 37 m and back (worst grain case above times 3.7): under 0.016 dB")
print(f"20 m: coil at 20 m: {2 * 20 * np.log10((.15 ** 2 / (.15 ** 2 + 20 ** 2)) ** 1.5):.0f} dB")
print(f"20 m: muons on a person, 3 m count 653 scaled by (3/20)^2: {653 * (3 / 20) ** 2:.0f}, noise {(653 * (3 / 20) ** 2) ** .5:.0f}, 2 % change {0.02 * 653 * (3 / 20) ** 2:.1f}")
print(f"aircraft or street noise at 50 Hz: wall {20 * np.log10(250 * 50) - 47:.0f} dB, echo in and out {2 * (20 * np.log10(250 * 50) - 47):.0f} dB under")

# P9.2.1 a 100 MHz 5G carrier; P9.2.6 one look per passing radar, every 4 to 12 s (assumed), breathing 0.2 to 0.5 Hz (assumed)
print(f"phone mast 100 MHz: distance cell {C / (2 * 100e6):.1f} m")
for T in (4, 12):
    print(f"radar pass every {T} s: {1 / T:.2f} looks a second; breathing needs over {2 * 0.2:.1f} to {2 * 0.5:.1f}")
# P9.2.6 an airport radar pulse about 1 MHz wide (assumed)
print(f"airport radar, 1 MHz pulse: distance cell {C / (2 * 1e6):.0f} m")
