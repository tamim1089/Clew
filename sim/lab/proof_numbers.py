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

print("\n--- 20 m stand-off (rows that start '20 m:' in proof/items.md) ---")
# air: out and back to a room about 50 m
for a, b, name in (((30, .5), (45, .5), "30 to 45 C"), ((35, .2), (35, .8), "20 to 80 % humidity")):
    d = abs(path_mm(*b, metres=50) - path_mm(*a, metres=50)); print(f"air, 50 m path, {name}: {d:.1f} mm = {360 * d / (C / 3.2e9 * 1000):.0f} degrees at 3.2 GHz")
g = math.atan((2.8 + 1.0) / 24.0); print(f"ground seen at {math.degrees(g):.0f} degrees; 5 mm loses {ament(.005, 4.8e9, math.sin(g)):.1f} dB, 2 cm loses {ament(.02, 4.8e9, math.sin(g)):.1f} dB")
# garden wall of height H, 20 m in front of the antenna (height h); the house face gap metres behind it is hidden below z
for name, H, gap in (("G501", 2.567, 3.11), ("G502", 1.959, 1.82), ("G503", 2.275, 2.39), ("G504", 2.644, 3.70), ("4 m wall", 4.0, 2.5)):
    print(f"{name}: face hidden below {H + (H - 2.8) * gap / 20:.2f} m from a 2.8 m pole")
print(f"height to see 1 m up the face over a 4 m wall, gap 2.5 m: {4 + (4 - 1) * 20 / 2.5:.0f} m")
print(f"35 degree beam at 22 m: {2 * 22 * math.tan(math.radians(17.5)):.0f} m wide")
for p in (25e-3, 100e-3):
    print(f"{p * 1000:g} mW e.i.r.p. at 20 m: {math.sqrt(30 * p) / 20:.3f} V/m, {3 / (math.sqrt(30 * p) / 20):.0f} times under 3 V/m")
print(f"depth cell {C / (2 * 3.2e9) * 100:.1f} cm; sideways {C / 3.2e9 * 27 / (2 * 15) * 100:.1f} cm at 27 m after a 15 m walk")
