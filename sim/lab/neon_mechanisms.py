"""Task 1.4: Exact quantitative physics budgets for ALL candidate mechanisms to bridge the
+12 dB sitting / +17 dB lying (median 50%) and >+30 dB (99%) people gap.
Zero GPU, pure NumPy.
"""
import math, json
import numpy as np

C0 = 299792458.0
K_B = 1.380649e-23
T0 = 290.0
NF = 10 ** 0.6  # 6 dB receiver NF
KTF = K_B * T0 * NF

# Baseline parameters from Clew sims:
#   32 stops x 120 s = 3840 s total, 1.6-4.8 GHz (fc=3.2 GHz, lam=9.37 cm), P_TX = 1 uW (-30 dBm)
#   Sitting gap: +12 dB (50%), >+30 dB (99%)
#   Lying gap:   +17 dB (50%), >+34 dB (99%)
#   Measured median one-way gain G_all(1.2 m) best stop from p4s3.tgz: ~ -66 dB (G501: -68.8/-68.0, G502: -63.9/-66.2)
#   Median all-link excess loss vs FSPL at 3.2 GHz: 19.5-28.0 dB (outer wall ~12 dB + 1-2 inner walls!)

print("=== 1. FORWARD-SCATTER SHADOW (OPPOSITE-SIDE BISTATIC TRANSMISSION) ===")
# Transmitter on side A, receiver on opposite side B, baseline L = 10 to 15 m across villa.
# Target at midpoint (d1 = d2 = L/2). Projected area of lying human ~ 0.3 m^2 (width w ~ 0.35-0.45 m, length ~ 1.7 m).
# Standing human projected area ~ 0.5-0.7 m^2 (width ~ 0.45 m, height ~ 1.7 m).
# Exact 1st Fresnel zone radius at midpoint: r_F1 = sqrt(lam * d1 * d2 / (d1 + d2)) = sqrt(lam * L / 4)
# Shadowing amplitude perturbation (Babinet / Kirchhoff diffraction):
#   |Delta E / E_0| ~ A_eff / (lam * L / 2)   (exact peak forward-scatter shadow for A << pi * r_F1^2!)
#   Wait: exact Fresnel integral for infinite strip of width w << 2*r_F1 gives |Delta E / E_0| = w / r_F1 (2D)
#   And for finite 3D patch of area A_body: |Delta E / E_0| = A_body / (lam * sqrt(d1*d2/L))... specifically:
#   Fraunhofer forward-scattering theorem (Optical Theorem!):
#     E_scat = - (j * k / (2*pi)) * E_0 * A_body * exp(-j*k*(d1+d2)) / (d1*d2)
#     E_dir  = E_0 * exp(-j*k*L) / L
#     => |Delta E / E_0| = A_body * (L / (lam * d1 * d2)) = A_body / (lam * L / 4) * (1/4)? NO!
#     Check units: [m^2] * [m] / ([m]*[m^2]) = dimensionless!
#     At d1=d2=L/2: L / (lam * L^2 / 4) = 4 / (lam * L) = 1 / r_F1^2!
#     So |Delta E / E_0| = A_body / r_F1^2! (Verify: for a full 1st Fresnel zone disk A = pi * r_F1^2, |dE/E0| = 2, exact Fresnel!)
#   And for BREATHING (chest moves dh = 3-8 mm on a lying human -> changes projected area slightly dA ~ 0.01 m^2, OR vertical phase shift?):
#     CRITICAL PHYSICS: In forward scatter along a straight line, a small motion PERPENDICULAR to the LOS changes path length
#     by ONLY dR ~ h * dh / (L/2) (2nd order! tiny!), and a small motion ALONG the LOS changes path length of the reflected wave
#     but NOT the transmitted ray — the shadow shifts ONLY by change in cross-section dA_breath!
for L in (10.0, 15.0):
    print(f"\n  Villa span L = {L:.0f} m (d1 = d2 = {L/2:.1f} m):")
    print(f"  {'f (GHz)':>7s} | {'lam(cm)':>7s} | {'r_F1(m)':>7s} | {'pi*rF1^2':>8s} | {'|dE/E0| lie':>11s} | {'dP lie(dB)':>10s} | {'|dE/E0| br':>10s} | {'dP br(dB)':>10s} | {'1/R^2 vs 1/R^4':>14s}")
    for f in (1.6e9, 2.4e9, 3.2e9, 4.8e9):
        lam = C0 / f
        rF1 = math.sqrt(lam * L / 4.0)
        area_F1 = math.pi * rF1**2
        # Lying human cross-section A_lie = 0.30 m^2; breathing change dA_br ~ 0.010 m^2 (1.0 m torso x 0.01 m silhouette change? generous!)
        A_lie = 0.30
        dA_br = 0.010
        # Exact ratio |Delta E / E_0| = A / r_F1^2 (capped at ~1 for full zone)
        dE_lie = A_lie / (rF1**2)
        dP_lie = 20.0 * math.log10(dE_lie)
        dE_br = dA_br / (rF1**2)
        dP_br = 20.0 * math.log10(dE_br)
        # Forward-scatter vs monostatic backscatter RCS at same frequency!
        # Forward scatter RCS: sigma_fwd = 4 * pi * A_body^2 / lam^2
        sigma_fwd = 4.0 * math.pi * A_lie**2 / lam**2
        sigma_mono = 10 ** (-1.1)  # -11 dBsm = 0.0794 m^2
        # Path factor comparison: bistatic 1-way (d1*d2)^-2 vs monostatic (d1)^-4 (both traverse 2 walls instead of 4!)
        # Wait: monostatic goes TX->wall->body->wall->RX = L_wall_1^2 * 1/d1^4
        # Bistatic goes TX->wall1->body->wall2->RX = L_wall_1 * L_wall_2 * 1/(d1^2 * d2^2)
        # SAME number of outer wall crossings (2)! The HUGE gain is sigma_fwd / sigma_mono!
        gain_fwd_vs_mono = 10.0 * math.log10(sigma_fwd / sigma_mono)
        # Note: forward scatter has NO wall saving if both sides go through an outer wall (2 walls total, same as monostatic 1-wall round trip!)
        # It gains sigma_fwd/sigma_mono PLUS coherent-shadow factor — ONLY for gross presence/walking, NOT breathing!
        print(f"  {f/1e9:7.1f} | {lam*100:7.2f} | {rF1:7.2f} | {area_F1:8.2f} | {dE_lie:11.3f} | {dP_lie:10.1f} | {dE_br:10.4f} | {dP_br:10.1f} | {gain_fwd_vs_mono:+11.1f} dB")

print("\n=== 2. OVERHEAD ROOF-DOWN NADIR APERTURE (REBAR ATTENUATION VS LYING RCS GAIN) ===")
# UAE concrete flat roof slab: typically 200-250 mm reinforced concrete with rebar mesh
#   - Dielectric loss of 200-250 mm concrete slab (dry to damp):
#     Dry concrete (eps_r~4.5, tan_d~0.04 at 3 GHz): alpha ~ 2.7 Np/m (~23 dB/m) -> 5.8 dB @ 25 cm
#     Normal/typical UAE concrete slab (eps_r~6, tan_d~0.08): ~60 dB/m -> 12-15 dB @ 20-25 cm (NIST IR 6055 / Zhekov: 20 cm solid concrete = 15-25 dB @ 2-5 GHz!)
#   - Rebar mesh grid screening (Casey / hollow-grid formula):
#     Typical UAE slab: 12-16 mm bars at 150-200 mm spacing (one or TWO mats, top & bottom!)
#     Transmission through wire grid (normal inc, polarization parallel to wires):
#       T_grid = |1 / (1 + j * Z_0 / (2 * Z_s))|^2, where Z_s = j * omega * L_s, L_s = (mu_0 * s / (2*pi)) * ln(s / (2*pi*r))
s_bar = 0.15  # 150 mm rebar spacing (also test 200 mm)
r_bar = 0.007 # 14 mm diameter -> radius 7 mm
print("  Single rebar mesh screening loss (normal inc, E parallel to bars, lossless PEC):")
print(f"  {'f (GHz)':>7s} | {'lam(cm)':>7s} | {'s=15cm d14':>10s} | {'s=20cm d12':>10s} | {'2 mats 15cm':>11s}")
for f in (1.6e9, 2.4e9, 3.2e9, 4.8e9):
    lam = C0 / f
    def mesh_loss_db(s, r):
        # Normalized grid susceptance B/Y0 = lam / (s * ln(s / (2*pi*r))) (Macfarlane/Kontorovich formula, valid for s < lam)
        if s >= lam:
            return 0.0  # grating / cutoff regime, wave passes easily between bars!
        den = s * math.log(s / (2.0 * math.pi * r))
        X_norm = (2.0 * s / lam) * math.log(s / (2.0 * math.pi * r))  # Wait: exact Casey: Z_s/Z_0 = j*(s/lam)*ln(s/(2*pi*r))
        # T = |2*Z_s / (Z_0 + 2*Z_s)|^2 -> loss = 10*log10(1 + 1/(4*(s/lam * ln(s/(2*pi*r)))^2))
        val = (s / lam) * math.log(s / (2.0 * math.pi * r))
        return 10.0 * math.log10(1.0 + 1.0 / (4.0 * val**2))
    l15 = mesh_loss_db(0.15, 0.007)
    l20 = mesh_loss_db(0.20, 0.006)
    print(f"  {f/1e9:7.1f} | {lam*100:7.2f} | {l15:8.1f} dB | {l20:8.1f} dB | {2*l15:9.1f} dB (approx)")

# Lying human nadir RCS vs horizontal edge-on RCS:
#   Flat torso/legs ~ 0.65 m^2 projected area. Specular flat-plate RCS: sigma_sp = 4*pi*A^2 / lam^2 (for flat plate normal to radar!)
#   Human body is curved & rough (cylinder/ellipsoid, reflection coef |Gamma|^2 ~ 0.50 at 3 GHz, skin eps_r~38):
#     Realistic nadir RCS of lying human (chest/back) ~ 0.3-1.0 m^2 (-5 to 0 dBsm), vs -11 dBsm standing/edge-on -> +6 to +11 dB (up to +15 dB at 4.8 GHz specular!).
#   Breathing motion at nadir: chest/belly moves STRAIGHT ALONG LOS (100% cosine projection, vs oblique/sideways average ~0.5!).
#     -> +3 to +6 dB motion gain!
#   Range savings: roof to floor = 3 m (vs 8-14 m horizontal!) -> (10/3)^4 = 123x = +21 dB!!
#   Wall savings: 1 roof slab (2-way) vs 1 outer + 1-2 inner walls (2-way)!
#     If rebar+slab one-way loss = 15-25 dB (30-50 dB 2-way!), then at upper floor:
#       Dry 20 cm concrete + s=20cm rebar @ 3.2 GHz (s > lam!): slab ~14 dB 1-way (28 dB 2-way) -> NET vs horizontal = -10 to +15 dB!
#       Damp/double-mat rebar 25 cm concrete @ 1.6 GHz: rebar ~2x5 dB + slab 18 dB = 28 dB 1-way (56 dB 2-way) -> WORSE!
print("\n  Net Overhead Nadir Link Budget (vs horizontal 1 uW at 10 m through 1 outer + 1 inner = 20 dB 1-way):")
for f_ghz, slab_1w, rebar_1w, rcs_gain, mot_gain in [
    (3.2, 12.0, 0.5, 10.0, 4.0),   # best case: 20cm dry RC, 15-20cm spacing (s > lam!)
    (3.2, 20.0, 1.5, 10.0, 4.0),   # typical damp/dense 25cm RC slab
    (1.6, 10.0, 5.0, 8.0, 4.0),    # lower freq, single rebar mat s=15cm
    (1.6, 16.0, 10.0, 8.0, 4.0),   # lower freq, double rebar mat s=15cm
]:
    range_gain = 40.0 * math.log10(10.0 / 3.0)  # +20.9 dB (3m roof-to-lying vs 10m horizontal!)
    wall_delta_2w = 2.0 * (20.0 - (slab_1w + rebar_1w))
    net_upper = range_gain + wall_delta_2w + rcs_gain + mot_gain
    # Ground floor must ALSO cross 1 intermediate RC floor slab (2x slab+rebar):
    net_ground = net_upper - 2.0 * (slab_1w + rebar_1w)
    print(f"    {f_ghz:.1f} GHz (slab={slab_1w:.0f}dB, rebar={rebar_1w:.1f}dB 1-way): "
          f"dRange={range_gain:+.1f}, dWall2w={wall_delta_2w:+.1f}, dRCS={rcs_gain:+.1f}, dMot={mot_gain:+.1f} "
          f"=> UPPER={net_upper:+.1f} dB | GROUND={net_ground:+.1f} dB")

print("\n=== 3. PASSIVE 1.6 GHz DICKE MICROWAVE RADIOMETRY (SKY/ASPHALT REFLECTION BUDGET) ===")
# A passive radiometer measures brightness temperature T_B (K):
#   T_human = 310 K (emissivity eps_h ~ 0.98 at 1.6 GHz -> T_B,human ~ 304 K)
#   T_room  = 295 K (22 C interior walls, emissivity ~ 0.95 -> T_B,room ~ 295 K)
#   Intrinsic indoor thermal contrast: dT_int = 310 - 295 = 15 K (bare skin) or ~8-10 K (clothed!)
#   Wait: What about the wall attenuation?
#     Kirchhoff's law! A passive wall of loss L (power transmission tau = 1/L) at physical temp T_wall emits (1 - tau) * T_wall!
#     So the brightness temperature contrast transmitted through a wall of one-way loss L_wall_dB is:
#       dT_trans = tau * dT_int  (ONE-WAY linear loss! NOT two-way!)
#     Wait: if T_ext_sky = 5 K (clear zenith sky @ 1.6 GHz!) reflects off the exterior wall with reflectivity R_ext ~ 0.25-0.35:
#       That adds a huge constant/spatially-varying background T_sky_refl ~ 0.30 * (5 K to 290 K) = 1.5 to 87 K,
#       PLUS asphalt/ground reflection ~ 0.30 * 310 K = 93 K, PLUS wall self-emission ~ (1-tau)*T_wall (315 K in UAE summer)!
#   Dicke radiometer thermal sensitivity (NETD / Delta T_min):
#     Delta T_min = 2 * T_sys / sqrt(B * tau_int)   (factor 2 for Dicke square-wave switching!)
T_sys = 350.0  # K (good uncooled LNA NF ~ 0.8 dB -> T_rx ~ 60 K, plus T_ant ~ 290 K looking at warm wall!)
B_rad = 100e6  # 100 MHz bandwidth (protected radio astronomy / clean slice around 1.4-1.6 GHz; 1.400-1.427 GHz is only 27 MHz!)
for tau_int in (1.0, 10.0, 120.0):
    dT_min_100 = 2.0 * T_sys / math.sqrt(B_rad * tau_int)
    dT_min_27 = 2.0 * T_sys / math.sqrt(27e6 * tau_int)
    print(f"  Dicke NETD (T_sys={T_sys:.0f} K, tau={tau_int:5.0f} s): B=100 MHz => {dT_min_100*1e3:6.2f} mK | B=27 MHz (1.41 GHz) => {dT_min_27*1e3:6.2f} mK")

dT_body_room = 10.0  # K (clothed human ~305 K vs 295 K room)
# Beam fill factor! Half-power beamwidth of a 0.5 m dish at 1.6 GHz (lam=18.75 cm):
#   HPBW ~ 1.2 * lam / D = 0.45 rad = 26 deg! At R = 5 m, footprint diameter = 2.3 m (area ~ 4.1 m^2)!
#   Lying human projected area ~ 0.5 m^2 => fill factor f_fill ~ 0.5 / 4.1 = 0.12!
D_ant = 0.5
lam_16 = C0 / 1.6e9
hpbw_deg = math.degrees(1.2 * lam_16 / D_ant)
R_rad = 5.0
foot_d = 2.0 * R_rad * math.tan(math.radians(hpbw_deg / 2.0))
foot_area = math.pi * (foot_d / 2.0)**2
f_fill_lie = min(0.5 / foot_area, 1.0)
print(f"\n  0.5 m aperture @ 1.6 GHz: HPBW={hpbw_deg:.1f} deg, footprint @ {R_rad:.0f} m = {foot_d:.2f} m ({foot_area:.2f} m^2), lying fill factor = {f_fill_lie:.3f}")
print(f"  {'Path':32s} | {'L_1w (dB)':>9s} | {'tau':>7s} | {'dT_at_rx (mK)':>13s} | {'SNR (10s,27M)':>13s} | {'Wall dT_1K clutter':>18s}")
for label, L_db in [
    ("1 dry hollow block (10 dB)", 10.0),
    ("1 dry hollow + 1 inner (18 dB)", 18.0),
    ("1 damp block wall (20 dB)", 20.0),
    ("1 outer + 2 inner (26 dB)", 26.0),
    ("1 glass window (low-E, 25 dB)", 25.0),
    ("1 clear glass window (2 dB)", 2.0),
]:
    tau = 10.0 ** (-L_db / 10.0)
    dT_rx = dT_body_room * f_fill_lie * tau  # K
    dT_min = 2.0 * T_sys / math.sqrt(27e6 * 10.0)
    # Wall physical temperature variation of 1 K produces (1 - tau) * 1.0 K = ~1000 mK clutter!
    wall_clutter_mK = (1.0 - tau) * 1000.0
    print(f"  {label:32s} | {L_db:9.1f} | {tau:7.4f} | {dT_rx*1e3:10.2f} mK | {dT_rx/dT_min:13.2f} | {wall_clutter_mK:14.0f} mK")

print("\n  Sky/asphalt reflection budget (exterior wall R_ext = 0.25 at 1.6 GHz):")
for bg_name, T_bg in [("Clear zenith sky (1.6 GHz)", 6.0), ("Warm horizon / building", 250.0), ("UAE summer asphalt", 330.0)]:
    print(f"    {bg_name:28s}: T_bg={T_bg:5.0f} K -> reflected = {0.25*T_bg:5.1f} K (1% R variation = {0.01*T_bg:4.2f} K = {10*T_bg:5.0f} mK!)")

print("\n=== 4. FLUSH-WALL CONTACT + 2x2 RX PANEL + POWER / DYNAMIC RANGE ===")
# Flush-wall contact removes:
#   - Free-space air gap standoff loss (~1-3 m each way: Wait! in Clew, walker is 0.25 m from garden wall + 2-3 m yard = ~3 m! Moving flush to house wall cuts 3 m -> 0 m: R_in ~ 4 m vs 7 m -> (7/4)^4 = 9.4x = +9.7 dB!)
#   - Garden wall completely bypassed! (If garden wall = 10-12 dB 1-way, bypassing it gives +20 to +24 dB 2-way — wait: in G501/G502 p4s3, garden wall is already 2.0-2.5 m or bypassed on some heights; let's check!)
#   - Air-to-wall reflection / Fresnel loss: matching dielectric gel/radome reduces reflection by ~1-2 dB 1-way (+2-4 dB 2-way).
#   - 2x2 RX patch panel (already measured in Clew people.md §3.13!): +2.1/+4.2/+5.7/+6.1/+6.0 dB at 1.6/2.4/3.2/4.0/4.8 GHz (+5.7 dB @ 3.2 GHz)!
#   - Wait: TX power 1 uW (-30 dBm) -> 10 mW (+10 dBm) = +40 dB; -> 100 mW (+20 dBm) = +50 dB!
#     BUT dynamic-range clutter limit! At 1 uW, exterior wall bounce is ~-30 dB below TX -> with 1 uW, clutter/thermal ratio =?
#     Compute exact exterior wall reflection power vs lying human echo power!
P_ext_wall_dB = -20.0   # direct exterior wall + near-field antenna coupling (~ -15 to -25 dB relative to TX)
G_1w_lie_best = -68.0   # dB (best stop one-way gain to interior spot, from p4s3.tgz)
# Wait: monostatic echo factor = |g|^2 * (sigma * 4pi / lam^2) * (4pi*dr/lam)^2
sigma_lie = 10 ** (-1.1)
lam_32 = C0 / 3.2e9
dr_lie = 0.0015  # 1.5 mm effective 1-axis rms (Kaneko belly/chest averaged over 30% of body)
echo_static_dB = 2 * G_1w_lie_best + 10 * math.log10(sigma_lie * 4 * math.pi / lam_32**2)
echo_mov_dB = echo_static_dB + 20 * math.log10(4 * math.pi * dr_lie / lam_32)
# Compare to thermal noise floor over T=120 s (32 places, 1.6-4.8 GHz):
#   kT * NF / T_eff, T_eff = 120/2 = 60 s per place => P_n = KTF / 60 = -207.8 dBW = -177.8 dBm!
P_n_dBm = 10 * math.log10(KTF / 60.0) + 30.0
for name, Ptx_dBm in [("1 uW (current UWB)", -30.0), ("10 mW (tactical)", +10.0), ("100 mW (tactical/Wi-Fi)", +20.0), ("1 W (licensed SAR)", +30.0)]:
    P_wall_dBm = Ptx_dBm + P_ext_wall_dB
    P_mov_dBm = Ptx_dBm + echo_mov_dB
    snr_th_dB = P_mov_dBm - P_n_dBm
    scr_static_dB = P_mov_dBm - P_wall_dBm  # Signal-to-Clutter Ratio! REQUIRED ADC/LO/phase-noise DR!
    # At 0.25 Hz offset, a typical synthesizer phase noise L(0.25 Hz) ~ -40 to -60 dBc/Hz; over 1/60 Hz = -58 to -78 dBc!
    # Plus ADC ENOB: 16-bit ENOB=12-13 bits -> ~75-80 dB instantaneous DR; 24-bit sigma-delta -> ~105-115 dB!
    print(f"  {name:24s}: P_wall={P_wall_dBm:+5.1f} dBm | P_mov={P_mov_dBm:+6.1f} dBm | SNR_th(1p)={snr_th_dB:+5.1f} dB | SCR_wall={scr_static_dB:+6.1f} dB (need {-scr_static_dB:.0f} dB DR/phase-noise!)")
print(f"  (Thermal floor @ 60 s coherent dwell, NF=6 dB: {P_n_dBm:.1f} dBm)")
print(f"  (Dynamic echo @ -68 dB 1-way, -11 dBsm, 1.5 mm rms: {echo_mov_dB:.1f} dB below P_TX; static echo {echo_static_dB:.1f} dB below P_TX)")
