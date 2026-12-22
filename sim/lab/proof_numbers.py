"""Small hand calculations behind rows of docs/debate/agents/proof/items.md. All results are calculated, not measured.
python sim/lab/proof_numbers.py"""
import math

C = 299792458.0

# Roughness (Ament / Rayleigh): loss of the mirror echo of a surface with rms height s, seen at cos(angle) c
ament = lambda s, f, c=1.0: -20 * math.log10(math.exp(-0.5 * (4 * math.pi * s * c * f / C) ** 2))
print("roughness loss of the mirror echo at 4.8 GHz, dB:", {f"{s} mm": round(ament(s / 1000, 4.8e9), 2) for s in (1, 3, 5)},
      "| 5 mm at cos 0.3:", round(ament(.005, 4.8e9, .3), 2))

# Air: radio refractivity N = 77.6 P/T + 3.73e5 e/T^2 (ITU-R P.453 form), P and e in hPa
def path_mm(t_c, rh, metres=20.0):
    T = t_c + 273.15; es = 6.112 * math.exp(17.62 * t_c / (243.12 + t_c)); N = 77.6 * 1013 / T + 3.73e5 * rh * es / T ** 2
    return N * 1e-6 * metres * 1000
for a, b, name in (((30, .5), (45, .5), "30 to 45 C at 50 % humidity"), ((35, .2), (35, .8), "20 to 80 % humidity at 35 C")):
    d = abs(path_mm(*b) - path_mm(*a)); print(f"air, 20 m path, {name}: {d:.1f} mm = {360 * d / (C / 3.2e9 * 1000):.0f} degrees at 3.2 GHz")

# Cases with no miss needed to claim 99 % with 95 % confidence, alone and with four claims at once
for k in (1, 4):
    print(f"cases with 0 misses for {k} claim(s) together:", math.ceil(math.log(.05 / k) / math.log(.99)))
print("2 of 2 houses pass: failure rate can still be", round(1 - .05 ** .5, 3))

# Exposure: power density of a transmitter at a distance, W/m2 (ICNIRP 2020 Table 5 public limit above 2 GHz: 10)
for p, d in ((1e-6, .3), (25e-3, .3), (25e-3, 1.0)):
    s = p / (4 * math.pi * d * d); print(f"{p * 1000:g} mW at {d} m: {s:.2g} W/m2, {10 / s:.0f} times under the limit")

# Walls on a real floor plan, if walls behind walls stay unseen: G502 share seen (first walls) times first-in-line share
print("real plan estimate of wall share shown:", [round(.75 * f, 2) for f in (.47, .68)])
