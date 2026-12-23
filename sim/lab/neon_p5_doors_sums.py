"""Neon P5 Doors & Stairs Specialist: 2-route exact 20 m physics sums + fast verified checks on aimed 20 m scans (G501-G505 ONLY).
NEVER opens, draws, builds, or pools G901-G903 or G401-G440.
Run: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_p5_doors_sums.py
"""
import os, sys, io, json, time, contextlib, warnings
warnings.filterwarnings("ignore")
t0 = time.time()
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.special import fresnel

# Guard: never touch sealed/exam houses
ALLOWED = {"G501", "G502", "G503", "G504", "G505"}

import things_physics as P

C0, E0 = P.C0, P.E0
F = P.F
WIN = P.WIN
k = 2 * np.pi * F / C0
db = P.db
rms = lambda x: float(np.sqrt(np.sum(WIN * np.abs(x) ** 2)))

def slab_rt(er, sig, d, f=F):
    return P.slab(er, sig, d, f)

# Materials
M_STEEL = -np.ones_like(F, complex)
R_GLASS8, T_GLASS8 = slab_rt(6.3, 0.02, 0.008)
# Coated low-e glass (6 ohm/sq sheet on double glass, matching ant/materials_output.txt)
eta0 = 376.730313668
R_COAT, T_COAT = slab_rt(6.0, 1.0 / (6.0 * 1e-5), 1e-5)
R_WOOD40, T_WOOD40 = slab_rt(*P.itu("wood"), 0.04)
R_CONC200, T_CONC200 = slab_rt(5.24, 0.0462 * (F / 1e9) ** 0.7822, 0.20) # ITU concrete 200mm
# NIST-matched sim concrete (villa_hard.py likely ~33 dB/200mm -> ~16.5 dB one way at 3.2 GHz)
R_GYP = None
R_IN, T_IN = P.R_IN, P.T_IN
R_OUT, T_OUT = P.R_OUT, P.T_OUT
R_DOOR_SIM = P.R_DOOR

print("=== PART 1: EXACT 2-ROUTE 20 m PHYSICS SUMS ===")

# 1a. Resolution & Cell Sizes (P5.4.13, P5.4.20, P5.11.1, P5.6.15)
print("\n[1a] Resolution (2 routes: analytical vs numerical PSF)")
for bw_mhz in (80, 320, 2800, 3200):
    r1 = C0 / (2 * bw_mhz * 1e6)
    # Route 2: numerical sinc pulse width (peak to first null = c/(2B), 3dB = 0.886*c/(2B))
    ff = np.linspace(1.6e9, 1.6e9 + bw_mhz * 1e6, 401)
    dr = np.linspace(0, 3 * r1, 6001)
    psf = np.abs(np.mean(np.exp(2j * np.pi * np.outer(2 * dr / C0, ff)), axis=1))
    r2_null = dr[np.argmin(psf[:int(len(dr) * 0.5)])]
    print(f"  BW {bw_mhz:4d} MHz: depth cell R1={r1*100:6.2f} cm | R2(first-null)={r2_null*100:6.2f} cm")

R27 = 27.0; lam32 = C0 / 3.2e9
for label, Lwalk, x0, x1 in [("center 12m walk", 12.0, -6.0, 6.0), ("walk end (one-sided 6m)", 6.0, 0.0, 6.0)]:
    r1 = lam32 * R27 / (2 * Lwalk)
    ants = np.linspace(x0, x1, 241)
    u_g = np.linspace(-0.5, 0.5, 2001)
    # Route 2: uniform aperture PSF 3.92 dB (sinc=0.637 -> width lambda*R/(2L)) & first-null
    k32 = 2 * np.pi / lam32
    dR = np.sqrt((ants[:, None] - u_g[None, :]) ** 2 + R27 ** 2) - np.sqrt(ants[:, None] ** 2 + R27 ** 2)
    psf = np.abs(np.mean(np.exp(-2j * k32 * dR), axis=0))
    half = u_g[psf >= np.sqrt(0.5)]
    r2_3db = float(half[-1] - half[0]) / 0.886  # sinc 3dB width is 0.886 * lambda*R/(2L)
    print(f"  Azimuth {label:24s} at 27m, 3.2GHz: R1={r1*100:5.2f} cm | R2(PSF_3dB/0.886)={r2_3db*100:5.2f} cm (3dB={float(half[-1]-half[0])*100:5.2f} cm)")

for label, dz in [("pole pair 2.3/2.8m (0.5m)", 0.5), ("drone span 2.3-6.0m (3.7m)", 3.7)]:
    r1 = lam32 * R27 / (2 * dz)
    zs = np.linspace(0, dz, 101); u_g = np.linspace(-4.0, 4.0, 4001)
    k32 = 2 * np.pi / lam32
    dR = np.sqrt((zs[:, None] - u_g[None, :]) ** 2 + R27 ** 2) - np.sqrt(zs[:, None] ** 2 + R27 ** 2)
    psf = np.abs(np.mean(np.exp(-2j * k32 * dR), axis=0))
    half = u_g[psf >= np.sqrt(0.5)]
    r2 = float(half[-1] - half[0]) / 0.886
    print(f"  Height {label:28s} at 27m, 3.2GHz: R1={r1:5.2f} m | R2={r2:5.2f} m")

# Helper: 2-route vertical height Fresnel integral
Z = np.arange(0.0, 3.5, 0.002)
def col_r1(z0, z1, h, R):
    """Route 1: numerical Riemann sum over height."""
    z = Z[(Z >= z0) & (Z < z1)]
    if len(z) == 0:
        z = np.linspace(z0, z1, 50)
        dz = (z1 - z0) / 50.0
    else:
        dz = 0.002
    return np.exp(-1j * np.outer(k, (z - h) ** 2 / R)).sum(1) * dz

def col_r2(z0, z1, h, R):
    """Route 2: exact closed-form scipy.special.fresnel."""
    scale = np.sqrt(C0 * R / (2.0 * F)) # sqrt(lambda * R / 2)
    s = np.sqrt(2.0) / scale
    S1, C1 = fresnel((z0 - h) * s)
    S2, C2 = fresnel((z1 - h) * s)
    return scale / np.sqrt(2.0) * ((C2 - C1) - 1j * (S2 - S1))

# Verify Route 1 vs Route 2 on full wall
err_col = max(abs(db(rms(col_r1(0, 3.5, h, 27.0)) / rms(col_r2(0, 3.5, h, 27.0)))) for h in (1.2, 1.5, 2.3, 2.8))
print(f"  [check] col_r1 vs col_r2 max diff on 3.5m wall: {err_col:.4f} dB")

ROWS = (1.2, 1.5, 2.3, 2.8)
gate = np.arange(-0.10, 0.451, 0.01)
def pulse_peak(s):
    return float(np.abs(np.exp(1j * np.outer(gate, 2 * k)) @ (WIN * s)).max())

# Focused horizontal narrow-strip factor (2 routes)
x_w = np.arange(-6, 6, 0.005); ants_12 = np.arange(-6, 6.01, 0.1)
tap_12 = np.cos(np.pi / 2 * np.abs(ants_12) / 6) ** 2
def horiz_strip(a, R=27.0):
    fr = F[::16]; out = []
    for wid in (a, 12.0):
        s = x_w[np.abs(x_w) < wid / 2]; tot = 0
        for f_ in fr:
            kk = 2 * np.pi * f_ / C0
            tot = tot + (tap_12 @ (np.exp(-2j * kk * np.sqrt((ants_12[:, None] - s[None]) ** 2 + R ** 2)).sum(1) * np.exp(2j * kk * np.sqrt(ants_12 ** 2 + R ** 2))))
        out.append(abs(tot))
    return out[0] / out[1]

s05 = horiz_strip(0.05); s10 = horiz_strip(0.10); s30 = horiz_strip(0.30); s80 = horiz_strip(0.80)
# Analytical effective tapered width: 1 / (sum(tap)/sum(tap*...) -> for cos^2 taper on [-L/2, L/2], integral of sinc gives ~2.0*lambda*R/(2*L) = 0.211 m -> 0.05/0.211 = -12.5 dB, band-weighted ~-13.5 dB)
L_eff_an = 0.05 / s05
print(f"  Focused strip vs long wall (27m, 12m walk): 5cm={db(s05):.1f} dB (L_eff={L_eff_an*100:.1f} cm), 10cm={db(s10):.1f} dB, 30cm={db(s30):.1f} dB, 80cm={db(s80):.1f} dB")

# 1b. P5.3.17 Threshold strip (13 mm metal at floor, 27 m)
print("\n[1b] P5.3.17 Threshold strip 13 mm metal at floor (27 m, vs 3.5 m inner block wall)")
for h in ROWS:
    r1 = db(rms(M_STEEL * col_r1(0.0, 0.013, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0)))
    r2 = db(rms(M_STEEL * col_r2(0.0, 0.013, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0)))
    # Also with floor bounce (things_physics.echo at 27m, 0.9m wide)
    e_thr = P.peak(P.echo(M_STEEL, -0.45, 0.45, 0.0, 0.0, 0.013, h, 27.0, floor=True))
    e_wal = P.peak(P.echo(R_IN, -60, 60, 0.0, 0.0, 3.5, h, 27.0, floor=True))
    # Worst-case incoherent upper bound (no phase offset, 0.013 / Fresnel_zone * |R_metal/R_in|)
    ub = db((0.013 / np.sqrt(lam32 * 27.0 / 2.0)) * (rms(M_STEEL) / rms(R_IN)))
    print(f"  h={h:.1f} m: R1={r1:+5.1f} dB | R2={r2:+5.1f} dB | w/floor-corner(0.9m,single-pos)={db(e_thr/e_wal):+5.1f} dB | no-phase-UB={ub:+5.1f} dB")

# 1c. P5.3.3 Steel door frame jamb (5 cm wide x 2.1 m tall vs 3.5 m, 27 m)
print("\n[1c] P5.3.3 Steel door frame jamb 5 cm x 2.1 m (and full 3.5 m) at 27 m vs inner block wall")
for h in ROWS:
    r1_21 = db(s05 * rms(M_STEEL * col_r1(0.0, 2.1, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0)))
    r2_21 = db(s05 * rms(M_STEEL * col_r2(0.0, 2.1, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0)))
    r1_35 = db(s05 * rms(M_STEEL * col_r1(0.0, 3.5, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0)))
    print(f"  h={h:.1f} m: 2.1m jamb R1={r1_21:+5.1f} dB | R2={r2_21:+5.1f} dB | (full 3.5m: {r1_35:+5.1f} dB)")

# 1d. P5.1.12 Front door (wood vs steel vs open, 2.1 m) against 20 cm OUTER hollow block at R=22 m
print("\n[1d] P5.1.12 Front door (2.1 m tall) vs 20 cm OUTER hollow block at R=22 m (dip = wall - door, + means weaker than wall)")
for label, leaf in [("open", None), ("wood 40mm ITU", R_WOOD40), ("wood sim", R_DOOR_SIM), ("steel", M_STEEL), ("coat glass", R_COAT)]:
    r1s, r2s = [], []
    for h in ROWS:
        sol1 = R_OUT * col_r1(0, 3.5, h, 22.0); d1 = sol1 - R_OUT * col_r1(0, 2.1, h, 22.0) + (0 if leaf is None else leaf * col_r1(0, 2.1, h, 22.0))
        sol2 = R_OUT * col_r2(0, 3.5, h, 22.0); d2 = sol2 - R_OUT * col_r2(0, 2.1, h, 22.0) + (0 if leaf is None else leaf * col_r2(0, 2.1, h, 22.0))
        r1s.append(db(pulse_peak(sol1) / pulse_peak(d1)))
        r2s.append(db(rms(sol2) / rms(d2)))
    print(f"  {label:14s}: R1(pulse) {' '.join(f'{x:+5.1f}' for x in r1s)} | R2(RMS) {' '.join(f'{x:+5.1f}' for x in r2s)}")

# 1e. P5.1.5 / P5.1.10 / P5.4.11 Shut doors vs 10 cm INNER block wall at R=27 m
print("\n[1e] P5.1.5/P5.1.10/P5.4.11 Doorways vs 10 cm INNER block wall at R=27 m (+dB = weaker than wall, -dB = louder)")
for label, leaf in [("open", None), ("wood 40mm ITU", R_WOOD40), ("wood sim", R_DOOR_SIM), ("glass 8mm", R_GLASS8), ("coat glass", R_COAT), ("steel", M_STEEL)]:
    r1s, r2s = [], []
    for h in ROWS:
        sol1 = R_IN * col_r1(0, 3.5, h, 27.0); d1 = sol1 - R_IN * col_r1(0, 2.1, h, 27.0) + (0 if leaf is None else leaf * col_r1(0, 2.1, h, 27.0))
        sol2 = R_IN * col_r2(0, 3.5, h, 27.0); d2 = sol2 - R_IN * col_r2(0, 2.1, h, 27.0) + (0 if leaf is None else leaf * col_r2(0, 2.1, h, 27.0))
        r1s.append(db(pulse_peak(sol1) / pulse_peak(d1)))
        r2s.append(db(rms(sol2) / rms(d2)))
    print(f"  {label:14s}: R1(pulse) {' '.join(f'{x:+5.1f}' for x in r1s)} | R2(RMS) {' '.join(f'{x:+5.1f}' for x in r2s)}")

# 1f. P5.2.2 Wood leaf (40 mm) folded flat against 10 cm inner block wall (2 routes)
print("\n[1f] P5.2.2 40 mm wood leaf flat against 10 cm inner block wall (2 routes: Fabry-Perot recursion vs 2x2 T-matrix)")
ew, sw = P.itu("wood"); nw = np.sqrt(ew - 1j * sw / (2 * np.pi * F * E0))
# Route 2: exact 2x2 wave-transfer matrix for wood(40mm) + air(g) + equivalent slab with R_IN
def tmat_layer(n, d):
    kd = k * n * d
    return np.cos(kd), 1j * np.sin(kd) / n, 1j * n * np.sin(kd), np.cos(kd)
for gap_cm in (0.0, 1.0, 2.0, 4.0):
    g = gap_cm / 100.0
    # Route 1: Fabry-Perot multiple bounce
    ph = np.exp(-2j * k * g)
    R_fp = R_WOOD40 + (T_WOOD40 ** 2) * R_IN * ph / (1.0 - R_WOOD40 * R_IN * ph)
    # Route 2: 2x2 transfer matrix terminating into load admittance Y_L = (1 - R_IN) / (1 + R_IN)
    A1, B1, C1, D1 = tmat_layer(nw, 0.04)
    A2, B2, C2, D2 = tmat_layer(np.ones_like(F), g)
    A = A1 * A2 + B1 * C2; B = A1 * B2 + B1 * D2; C = C1 * A2 + D1 * C2; D_ = C1 * B2 + D1 * D2
    YL = (1.0 - R_IN) / (1.0 + R_IN)
    Yin = (C + D_ * YL) / (A + B * YL)
    R_tm = (1.0 - Yin) / (1.0 + Yin)
    err_tm = np.max(np.abs(R_fp - R_tm))
    p_wall = pulse_peak(R_IN)
    p_comb = pulse_peak(R_fp * np.exp(2j * k * (0.04 + g)))
    env_w = np.abs(np.exp(1j * np.outer(gate, 2 * k)) @ (WIN * R_IN))
    env_c = np.abs(np.exp(1j * np.outer(gate, 2 * k)) @ (WIN * R_fp * np.exp(2j * k * (0.04 + g))))
    shift_cm = (gate[np.argmax(env_c)] - gate[np.argmax(env_w)]) * 100
    d_rms1 = db(rms(R_fp) / rms(R_IN)); d_rms2 = db(rms(R_tm) / rms(R_IN))
    d_pk = db(p_comb / p_wall)
    print(f"  air gap {gap_cm:.0f} cm: R1 dRMS={d_rms1:+5.2f} dB | R2(T-mat) dRMS={d_rms2:+5.2f} dB (max|dR|={err_tm:.1e}) | dPeak={d_pk:+5.2f} dB | shift={shift_cm:+4.1f} cm | thick={4.0/(C0/(2*3.2e9)*100):.2f} cells")

# 1g. P5.2.4 Open by a hand width (10 cm gap in 0.9 m wood door, 27 m)
print("\n[1g] P5.2.4 Hand-width (10 cm) open gap in 0.9 m door at 27 m")
theta_deg = float(np.degrees(np.arcsin(0.10 / 0.90)))
off_r1 = 27.0 * np.tan(np.radians(theta_deg))
off_r2 = 27.0 * (0.10 / np.sqrt(0.90 ** 2 - 0.10 ** 2))
print(f"  Leaf tilt={theta_deg:.2f} deg | flash offset R1={off_r1:.2f} m, R2={off_r2:.2f} m")
for h in ROWS:
    # 10 cm focused gap in solid wall: amplitude left = 1 - s10 * (1 - lintel/wall)
    lintel_frac = rms(col_r2(2.1, 3.5, h, 27.0)) / rms(col_r2(0.0, 3.5, h, 27.0))
    # Route 1: focused complex sum with 10 cm gap at height 0..2.1
    # Route 2: analytical 1 - s10*(1 - F_lintel)
    gap_dip_r2 = -db(abs(1.0 - s10 * (1.0 - col_r2(2.1, 3.5, h, 27.0).mean() / col_r2(0.0, 3.5, h, 27.0).mean())))
    # Wood leaf alone vs wall (flash strength if antenna hits the rotated normal)
    leaf_vs_wall = db(rms(R_WOOD40 * col_r2(0.0, 2.1, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0)))
    print(f"  h={h:.1f} m: 10 cm open-gap dip={gap_dip_r2:+4.1f} dB | rotated 40mm wood leaf alone vs wall={leaf_vs_wall:+5.1f} dB")

# 1h. P5.4.8 Fridge (0.8 x 1.8 m) & P5.4.7/P5.2.7 Wardrobe (1.6 x 2.2 m) at 27 m
print("\n[1h] P5.4.8 Fridge (0.8x1.8 m metal) & P5.4.7 Wardrobe (1.6x2.2 m chipboard) at 27 m vs inner block wall")
for name, mat_R, h_fac, z1 in [("fridge 0.8x1.8m metal", M_STEEL, s80, 1.8), ("wardrobe 1.6x2.2m chip", P.R["chipboard"], 1.0, 2.2)]:
    r1s, r2s = [], []
    for h in ROWS:
        r1s.append(db(h_fac * rms(mat_R * col_r1(0.0, z1, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0))))
        r2s.append(db(h_fac * rms(mat_R * col_r2(0.0, z1, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0))))
    print(f"  {name:24s}: R1 {' '.join(f'{x:+5.1f}' for x in r1s)} | R2 {' '.join(f'{x:+5.1f}' for x in r2s)}")
print(f"  Wardrobe depth 0.60 m = {0.60 / (C0/(2*3.2e9)):.1f} depth cells (3.2 GHz) / {0.60 / (C0/(2*2.8e9)):.1f} cells (2.8 GHz)")

# 1i. P5.4.6 Concrete column (0.30 m wide, full height) at 27 m
print("\n[1i] P5.4.6 Concrete column (0.30 m wide, full height, 200 mm solid concrete) at 27 m")
col_r1_db = db(s30 * rms(R_CONC200) / rms(R_IN)) # isolated 30cm strip
# Flush in wall: reflection coefficient changes from R_IN to R_CONC200 over 30 cm -> wall - (R_IN - R_CONC200)*s30
flush_diff = db(rms(R_CONC200) / rms(R_IN))
loss_2w_itu = 2 * db(rms(T_CONC200))
print(f"  Flush 200mm concrete vs inner block |R|: {flush_diff:+5.2f} dB (0.30m > 0.105m cell) | ITU 200mm 2-way loss: {loss_2w_itu:.1f} dB")

# 1j. P5.6.9 Stair rail (4 cm steel at 0.96-1.00 m; 1.0 m glass balustrade 0-1.0 m) at 27 m
print("\n[1j] P5.6.9 Stair rail at 27 m vs 3.5 m inner block wall")
for name, mat_R, z0, z1 in [("4cm steel rail 0.96-1.00m", M_STEEL, 0.96, 1.00), ("1.0m glass balustrade 0-1m", R_GLASS8, 0.0, 1.0)]:
    r1s, r2s = [], []
    for h in ROWS:
        r1s.append(db(rms(mat_R * col_r1(z0, z1, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0))))
        r2s.append(db(rms(mat_R * col_r2(z0, z1, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0))))
    print(f"  {name:28s}: R1 {' '.join(f'{x:+5.1f}' for x in r1s)} | R2 {' '.join(f'{x:+5.1f}' for x in r2s)}")

# 1k. P5.6.16 Roof exit (z=7.0..9.5 m, R=25 m) & P5.6.4 Steel stairs & P5.6.15 Lift car
print("\n[1k] P5.6.16 Roof exit (z=7.0-9.5 m, R=25 m), P5.6.4 Steel stairs, P5.6.15 Lift car")
Z_hi = np.arange(7.0, 9.5, 0.002)
for h in (2.3, 2.8, 4.5, 6.0):
    c1 = np.exp(-1j * np.outer(k, (Z_hi - h) ** 2 / 25.0)).sum(1) * 0.002
    c2 = col_r2(7.0, 9.5, h, 25.0)
    ref_w = col_r2(0.0, 3.5, min(h, 3.0), 25.0)
    ang = np.degrees(np.arctan((8.25 - h) / 25.0))
    print(f"  Roof exit from h={h:.1f} m (elev {ang:4.1f} deg): R1={db(rms(c1)/rms(ref_w)):+5.1f} dB | R2={db(rms(c2)/rms(ref_w)):+5.1f} dB vs wall at ant height")
# P5.6.4 Steel stairs: 2-bounce corner ratio vs bare concrete
r_conc_half = (1 - np.sqrt(5.24)) / (1 + np.sqrt(5.24)) # lossless eps=5.24 Fresnel reflection ~ -0.391 -> -8.15 dB
print(f"  P5.6.4 Steel vs concrete 2-bounce corner: R1(slab)={2*db(rms(M_STEEL)/rms(R_CONC200)):+.1f} dB | R2(Fresnel halfspace)={2*db(1.0/abs(r_conc_half)):+.1f} dB")
for h in (2.3, 2.8):
    riser_r1 = db(rms(M_STEEL * col_r1(h - 0.05, h + 0.20, h, 27.0)) / rms(R_IN * col_r1(0.0, 3.5, h, 27.0)))
    riser_r2 = db(rms(M_STEEL * col_r2(h - 0.05, h + 0.20, h, 27.0)) / rms(R_IN * col_r2(0.0, 3.5, h, 27.0)))
    print(f"  P5.6.4 Single 25cm steel riser at h={h:.1f} m, 27m: R1={riser_r1:+.1f} dB | R2={riser_r2:+.1f} dB vs block wall")

print(f"\n[Part 1 done in {time.time()-t0:.2f} s]")

print("\n=== PART 2: VERIFIED CHECKS ON AIMED 20 m SCANS (G501-G505 ONLY) ===")
import crane_over as O, crane_far_c as RC, crane_far_score as S, crane_far_v4 as V4

# 2a. P5.1.12 Front door in aimed 20 m scans (G501-G505 over & low) + P5.11.2 shut ratio
print("\n[2a] P5.1.12 Front doors & P5.11.2 shut ratio across G501-G505")
tot_in_shut = tot_in_open = tot_out = 0
for h in sorted(ALLOWED):
    os.environ["VILLA"] = h; os.environ["HARD"] = "1"; os.environ["SIDE"] = "front"
    import importlib, villa as V
    importlib.reload(V)
    fdoors = [f for f in V.FURNITURE if f["name"].startswith("door_")]
    f_fac = [f for f in fdoors if "facade" in f["name"]]
    n_in = sum(len(w["doors"]) for w in V.WALLS if w.get("grp") == "in")
    n_in_sh = sum(1 for f in fdoors if not any(x in f["name"] for x in ("facade", "back", "west", "east")))
    n_out = sum(len(w["doors"]) for w in V.WALLS if w.get("grp") == "out")
    tot_in_shut += n_in_sh; tot_in_open += (n_in - n_in_sh); tot_out += n_out
    fac = next(w for w in V.WALLS if w["name"] == "facade")
    mat_fac = [f["mat"] for f in f_fac]
    # Measure facade echo at front door vs solid facade beside it in aimed _over and _low scans
    res_str = []
    for tag, path in [("over", f"results/neon/raw_hollow_{h}_front_far20_pole_back10_over.npz"),
                      ("low", f"results/neon/raw_hollow_{h}_front_far20_pole_back10_low_v_raven_yard_gone.npz")]:
        if not os.path.exists(path): continue
        d = np.load(path)
        H_, tx, rx, freqs, a = d["H_hollow"].astype(complex), d["tx"].astype(float), d["rx"].astype(float), d["freqs"].astype(float), float(d["dist"])
        close = np.abs(rx[:, 0] - tx[:, 0]) < 0.15
        xm = 0.5 * (tx[close, 0] + rx[close, 0])
        # Matched filter to face (2*a)
        L0 = np.sqrt((rx[close, 0] - tx[close, 0])**2 + (rx[close, 2] - tx[close, 2])**2 + (2 * a)**2)
        amp = np.abs(np.sum(H_[close] * np.exp(2j * np.pi * L0[:, None] * freqs[None, :] / C0) * WIN[None, :], axis=1))
        lv = db(amp)
        for da, db_ in fac["doors"]:
            in_d = (xm >= da) & (xm <= db_)
            bes = ((xm >= da - 1.5) & (xm < da - 0.1)) | ((xm > db_ + 0.1) & (xm <= db_ + 1.5))
            # exclude windows from beside
            for wa, wb, wz0, wz1, _ in fac["windows"]:
                if wz0 < 2.5: bes &= ~((xm >= wa) & (xm <= wb))
            if in_d.any() and bes.any():
                diff = float(np.median(lv[in_d]) - np.median(lv[bes]))
                res_str.append(f"{tag}:{diff:+.1f}dB(n={in_d.sum()}/{bes.sum()})")
    print(f"  {h}: facade door {fac['doors']} mat={mat_fac} | inner shut/tot={n_in_sh}/{n_in} | {' | '.join(res_str)}")
print(f"  G501-G505 totals: inner shut {tot_in_shut}/{tot_in_shut+tot_in_open} ({tot_in_shut/(tot_in_shut+tot_in_open):.2f}), all doors shut {(tot_in_shut+tot_out)/(tot_in_shut+tot_in_open+tot_out):.2f}")

# 2b. P5.4.12 Upstairs-only share + P5.11.4 Doorways on found walls + P5.4.13 Walk-end vs mid (aimed _over G501-G505)
print("\n[2b] P5.4.12 (upstairs-only share), P5.11.4 (doorways on found walls), P5.4.13 (walk-end <=1.5m vs mid)")
u_tot = [0, 0, 0] # up_only, all_drawn, up_only_moved1m
d_found = [0, 0, 0, 0] # doors_on_found_wall_20pct, doors_with_beside_line, total_doors, total_ground_doors
we_tot = np.zeros(4) # end_hit, end_n, mid_hit, mid_n
for h in sorted(ALLOWED):
    for s in ("front", "back"):
        p = f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"
        if not os.path.exists(p): continue
        q = O.load(h, s); M = O.lines(q)
        G_w = [w for w in q["W"] if w["z"][0] < 3]; U_w = [w for w in q["W"] if w["z"][0] > 3]
        on = lambda W, k_, p_, sh=0.: any(w["a"] < q["u"][k_] < w["b"] and abs(w["at"] + sh - p_) <= 0.3 for w in W)
        up_only = sum(on(U_w, k_, p_) and not on(G_w, k_, p_) for k_, p_ in M)
        up_m1 = sum(on(U_w, k_, p_, 1.0) and not on(G_w, k_, p_, 0.0) for k_, p_ in M)
        u_tot[0] += up_only; u_tot[1] += len(M); u_tot[2] += up_m1
        # P5.11.4: for each inner doorway on this side's facing walls (ground+up), is its wall drawn?
        for w in q["W"]:
            if not w["doors"]: continue
            # wall lanes (excluding doors)
            w_lanes = [k_ for k_, x in enumerate(q["u"]) if w["a"] < x < w["b"] and not any(a_ <= x <= b_ for a_, b_ in w["doors"])]
            w_hit = sum(any(kk == k_ and abs(pp - w["at"]) <= 0.2 for kk, pp in M) for k_ in w_lanes)
            w_frac = w_hit / max(len(w_lanes), 1)
            for a_, b_ in w["doors"]:
                bes = [k_ for k_ in w_lanes if (a_ - 1.0 <= q["u"][k_] < a_) or (b_ < q["u"][k_] <= b_ + 1.0)]
                bes_hit = sum(any(kk == k_ and abs(pp - w["at"]) <= 0.2 for kk, pp in M) for k_ in bes)
                d_found[0] += (w_frac >= 0.25)
                d_found[1] += (bes_hit >= 2)
                d_found[2] += 1
                if w["z"][0] < 3: d_found[3] += 1
        # P5.4.13: walk-end (within 1.5 m of u[0] or u[-1]) vs middle
        u0, u1 = q["u"][0], q["u"][-1]
        for w in q["W"]:
            for k_, x in enumerate(q["u"]):
                if not (w["a"] < x < w["b"]) or any(a_ <= x <= b_ for a_, b_ in w["doors"]): continue
                is_end = (x - u0 <= 1.5) or (u1 - x <= 1.5)
                hit = any(kk == k_ and abs(pp - w["at"]) <= 0.2 for kk, pp in M)
                i = 0 if is_end else 2
                we_tot[i] += hit; we_tot[i+1] += 1
        print(f"  {h} {s:5s}: drawn={len(M)*0.1:4.1f}m | up_only={up_only*0.1:4.1f}m ({up_only/max(len(M),1):.2f}, mov1m {up_m1/max(len(M),1):.2f})")
print(f"  ALL 9 over-wall scans (5 houses): up_only={u_tot[0]*0.1:.1f}/{u_tot[1]*0.1:.1f}m ({u_tot[0]/u_tot[1]:.2f}), moved 1m={u_tot[2]/u_tot[1]:.2f}")
print(f"  P5.11.4 Doorways on found walls (G501-G505, 9 over-wall scans, {d_found[2]} doorway views): wall>=25% drawn={d_found[0]}/{d_found[2]} ({d_found[0]/d_found[2]:.2f}) | >=2 beside lanes drawn={d_found[1]}/{d_found[2]} ({d_found[1]/d_found[2]:.2f})")
print(f"  P5.4.13 Walk-end (<=1.5m from end) vs mid: end={we_tot[0]/we_tot[1]:.2f} ({int(we_tot[1])} lanes) | mid={we_tot[2]/we_tot[3]:.2f} ({int(we_tot[3])} lanes)")

# 2c. P5.3.7 & P5.2.5 Row-change (hi - lo) doorway AUC on AIMED unseen houses G501, G503, G504, G505 (all & shut-only + shifted control)
print("\n[2c] P5.3.7 & P5.2.5 Row-change doorway AUC on aimed 20 m scans (G501, G503, G504, G505)")
def row_split_auc(path, h_lo_idx=0, h_hi_idx=1):
    d = dict(np.load(path))
    zs = sorted(set(np.round(d["tx"][:, 2], 2).tolist()))
    if len(zs) < 2: return None
    res = {}
    for idx, z in ((0, zs[h_lo_idx]), (1, zs[h_hi_idx])):
        k_ = (np.round(d["tx"][:, 2], 2) == z) & (np.round(d["rx"][:, 2], 2) == z)
        sub = dict(d, H_hollow=d["H_hollow"][k_], tx=d["tx"][k_], rx=d["rx"][k_])
        tmp = f"/tmp/neon_row_{idx}_{os.path.basename(path)}"
        np.savez(tmp, **sub)
        with contextlib.redirect_stdout(io.StringIO()):
            res[idx] = RC.load(tmp)
        os.remove(tmp)
    a, b = res[0], res[1]; u, v = a["u"], a["v"]
    h = os.path.basename(path).split("_")[2]
    s = os.path.basename(path).split("_")[3]
    os.environ["VILLA"] = h; os.environ["HARD"] = "1"; os.environ["SIDE"] = s
    import importlib, villa as V; importlib.reload(V)
    shut_set = {f["name"] for f in V.FURNITURE if f["name"].startswith("door_")}
    tot_all = np.zeros(2); tot_shut = np.zeros(2); n_all = n_shut = 0
    for w in S.walls_of(h, s):
        lanes = np.where((u > w["a"]) & (u < w["b"]))[0]; near = np.abs(v - w["at"]) <= 0.15
        if not len(lanes) or not near.any() or not w["doors"]: continue
        dv = b["Az"][lanes][:, near].max(1) - a["Az"][lanes][:, near].max(1); x = u[lanes]
        door_all = np.zeros(len(x), bool); door_sh = np.zeros(len(x), bool)
        for ki, (d0, d1) in enumerate(w["doors"]):
            m = (x >= d0) & (x <= d1)
            door_all |= m; n_all += 1
            if f"door_{w['name']}_{ki}" in shut_set:
                door_sh |= m; n_shut += 1
        blank = ~door_all
        if door_all.any() and blank.any():
            aa, bb = dv[door_all], dv[blank]
            tot_all += ((aa[:, None] > bb[None]).sum() + 0.5 * (aa[:, None] == bb[None]).sum(), aa.size * bb.size)
        if door_sh.any() and blank.any():
            aa, bb = dv[door_sh], dv[blank]
            tot_shut += ((aa[:, None] > bb[None]).sum() + 0.5 * (aa[:, None] == bb[None]).sum(), aa.size * bb.size)
    return tot_all, tot_shut, n_all, n_shut, zs

for tag in ("pole_back10", "pole_back10_over"):
    p_all = np.zeros(2); p_sh = np.zeros(2); na_t = ns_t = 0
    for h in ("G501", "G503", "G504", "G505"):
        p = f"results/neon/raw_hollow_{h}_front_far20_{tag}.npz"
        if not os.path.exists(p): continue
        ta, ts, na, ns, zs = row_split_auc(p)
        p_all += ta; p_sh += ts; na_t += na; ns_t += ns
        print(f"  {h} front {tag:16s} rows {zs}: all={ta[0]/max(ta[1],1):.2f} ({na}d) | shut-only={ts[0]/max(ts[1],1):.2f} ({ns}d)")
    print(f"  POOLED 4 unseen houses ({tag}): all={p_all[0]/p_all[1]:.2f} ({na_t}d) | shut-only={p_sh[0]/p_sh[1]:.2f} ({ns_t}d)")

# 2d. P5.6.1 & P5.6.6 Stair step-comb on aimed 20 m LOW-ROW (1.2, 1.5 m, yard gone) scans of G501 & G503!
print("\n[2d] P5.6.1 / P5.6.6 / P5.6.11 / P5.6.19 Stair check on aimed 20 m low-row (G501, G503) & back over-wall scans")
for h in ("G501", "G503"):
    p = f"results/neon/raw_hollow_{h}_front_far20_pole_back10_low_v_raven_yard_gone.npz"
    with contextlib.redirect_stdout(io.StringIO()):
        q = RC.load(p)
    import villa as V
    sx0, sx1 = V.STAIRS["x"]; st_y0, st_n, st_run = V.STAIRS["y0"], V.STAIRS["n"], V.STAIRS["run"]
    u, v, A = q["u"], q["v"], q["Az"]; xc = 0.5 * (sx0 + sx1); i_true = np.argmin(np.abs(u - xc))
    def comb_rank(y0_off, run_c):
        ys = [st_y0 + y0_off + run_c * k_ for k_ in range(1, 7)]
        col_s = np.array([np.mean([A[i, np.argmin(np.abs(v - yk))] for yk in ys]) for i in range(len(u))])
        win_s = np.array([col_s[np.abs(u - ui) <= 0.45].mean() for ui in u])
        return 100.0 * np.mean(win_s > win_s[i_true]), float(u[np.argmax(win_s)])
    r_true, b_true = comb_rank(0.0, st_run)
    r_half, _ = comb_rank(0.14, st_run)
    r_1m, _ = comb_rank(1.0, st_run)
    r_bad, _ = comb_rank(0.0, 0.40)
    print(f"  {h} low(1.2/1.5m, no yard): true stair beaten by {r_true:3.0f}% (best x={b_true:.1f} vs {xc:.2f}) | wrong +14cm={r_half:3.0f}%, +1m={r_1m:3.0f}%, run0.40={r_bad:3.0f}%")
# Also check G501-G504 back over-wall scans over the stair depth from back!
for h in ("G501", "G502", "G503", "G504"):
    q = O.load(h, "back"); M = O.lines(q)
    import villa as V
    sx0, sx1 = V.STAIRS["x"]; Dp = float(V.OUT["depth"])
    ys_back = [Dp - (V.STAIRS["y0"] + V.STAIRS["run"] * k_) for k_ in range(1, V.STAIRS["n"] + 1)]
    st_lines = sum(1 for k_, pp in M if sx0 <= q["u"][k_] <= sx1 and min(ys_back) - 0.3 <= pp <= max(ys_back) + 0.3)
    print(f"  {h} back over-wall: stair from back is {min(ys_back):.1f}-{max(ys_back):.1f} m deep (risers face away), drawn lines in stair box={st_lines*0.1:.1f} m")

# 2e. P5.1.20 Corridor/hallway doors in frozen 1 m JSONs (solve_G50[2-5]_front_frozen.json)
print("\n[2e] P5.1.20 Corridor/hallway wall doors in frozen 1 m JSONs (G502-G505)")
hall_aucs, other_aucs = [], []
for h in ("G502", "G503", "G504", "G505"):
    J = json.load(open(f"results/oneside/around/things5/solve_{h}_front_frozen.json"))
    C = np.array([[c[1], c[2], c[3], c[4], c[6]] for c in J["cands"]], float) # at, m, w, low, cls
    # Match wall names from villa
    os.environ["VILLA"] = h; os.environ["HARD"] = "1"
    import importlib, villa as V; importlib.reload(V)
    hall_ats = [(w["axis"], round(w["at"], 2)) for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < 3 and "hall" in w["name"]]
    no = C[C[:, 4] == -1, 3]
    for c in J["cands"]:
        if c[6] in (1, 2):
            is_hall = (c[0], round(c[1], 2)) in hall_ats
            r = float(np.mean(no < c[4]) + 0.5 * np.mean(no == c[4]))
            (hall_aucs if is_hall else other_aucs).append(r)
print(f"  Frozen 1m v2: hall-wall doorway candidates n={len(hall_aucs)} mean AUC={np.mean(hall_aucs) if hall_aucs else np.nan:.2f} | non-hall n={len(other_aucs)} mean AUC={np.mean(other_aucs) if other_aucs else np.nan:.2f}")
print(f"\nALL DONE in {time.time()-t0:.2f} s")
