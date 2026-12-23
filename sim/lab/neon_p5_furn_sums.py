"""Neon P5 Furniture Specialist: 2-route exact 20 m physics verification for P5.7.*, P5.8.*, P5.9.*, P5.10.*.
CALCULATED (physical optics, Fresnel integrals, closed-form radar equation), nothing measured.
Setup: radar 20 m outside a 2.0 m garden wall (22.1 m to facade, 27.1 m to a piece 5 m inside),
1.6-4.8 GHz (centre 3.2 GHz, lambda 0.09369 m), 12 m and 20 m focused walks, V and H pol.
NEVER touches G901-G903 or G401-G440. Runs <5 s on 1 core.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_p5_furn_sums.py"""
import io, os, sys, contextlib, time
import numpy as np
from scipy.special import fresnel

t0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ.setdefault("HARD", "1")
os.environ.setdefault("VILLA", "G502")

with contextlib.redirect_stdout(io.StringIO()):
    import things_physics as P

C = P.C0
F = P.F
W = P.WIN
LAM = C / 3.2e9
R_GW = 20.0
H_GW = 2.0
R_FAC = 22.1
R_TGT = 27.1
E0 = P.E0
K_F = 2 * np.pi * F / C
GW_LOSS_DB = 25.0  # nominal two-way 20 cm hollow block garden wall loss (NIST IR 6055: 21.8-29.8 dB)
GW_AMP = 10.0 ** (-GW_LOSS_DB / 20.0)


def db20(x):
    return 20.0 * np.log10(np.maximum(np.abs(x), 1e-15))


def db10(x):
    return 10.0 * np.log10(np.maximum(x, 1e-30))


def fres_refl(er, graze, pol):
    """Complex Fresnel reflection amplitude for half-space permittivity er at grazing angle graze."""
    s, c = np.sin(graze), np.cos(graze)
    q = np.sqrt(er - c * c + 0j)
    return (s - q) / (s + q) if pol == "H" else (er * s - q) / (er * s + q)


# ---------------------------------------------------------------------------
# PART 1: Exact 20 m sightline & garden-wall geometry (2 routes)
# ---------------------------------------------------------------------------
print("=== PART 1: 20 m GEOMETRY & GARDEN WALL SIGHTLINES (R_gw=20, H_gw=2.0, R_tgt=27.1 m) ===")
Z_CLEAR = {}
for h in (1.2, 1.5, 2.3, 2.8, 4.5, 6.0, 8.0, 10.0):
    z_clear_1 = max(0.0, (H_GW - h * (R_TGT - R_GW) / R_TGT) * R_TGT / R_GW)
    zs = np.linspace(0.0, 3.5, 3501)
    ok = zs[h + (zs - h) * (R_GW / R_TGT) >= H_GW]
    z_clear_2 = float(ok[0]) if len(ok) else 99.0
    assert abs(z_clear_1 - z_clear_2) < 0.002 or (z_clear_1 > 3.5 and z_clear_2 > 90)
    Z_CLEAR[h] = z_clear_1
    dep0 = np.degrees(np.arctan(h / R_TGT))
    dep05 = np.degrees(np.arctan((h - 0.5) / R_TGT))
    fc1, fc3 = 1.0 * h / (R_TGT - 1.0), 3.0 * h / (R_TGT - 3.0)
    print(f"h={h:4.1f} m | dep(z=0/0.5)={dep0:4.1f}/{dep05:4.1f} deg | z_clear_gw={z_clear_1:4.2f} m | fc z_max(1m/3m)={fc1:4.2f}/{fc3:4.2f} m")

for z_t in (0.0, 0.15, 0.30):
    h_req = (H_GW - z_t * R_GW / R_TGT) * R_TGT / (R_TGT - R_GW)
    assert abs(h_req + (z_t - h_req) * (R_GW / R_TGT) - H_GW) < 1e-12
    print(f"P5.9.14 z={z_t:.2f} m clears 2.0 m garden wall only for h >= {h_req:.2f} m")

# ---------------------------------------------------------------------------
# PART 2: Focused 12 m walk width factor at R=27.1 m (2 routes)
# ---------------------------------------------------------------------------
print("\n=== PART 2: FOCUSED 12 m WALK WIDTH FACTOR AT R=27.1 m (2 ROUTES) ===")
ants = np.arange(-6.0, 6.01, 0.25)
tap = np.cos(np.pi / 2 * np.abs(ants) / 6.0) ** 2
fr_sub = np.linspace(1.6e9, 4.8e9, 7)
k0 = 2 * np.pi / LAM


def focused_width_r1(wid):
    npts = max(21, min(151, int(round(wid / 0.015)) + 1))
    s = np.linspace(-wid / 2, wid / 2, npts)
    dx = wid / (npts - 1)
    d_sa = np.sqrt((ants[:, None] - s[None, :]) ** 2 + R_TGT ** 2)
    d_0a = np.sqrt(ants ** 2 + R_TGT ** 2)
    tot = 0j
    for f in fr_sub:
        k = 2 * np.pi * f / C
        tot += tap @ ((np.exp(-2j * k * d_sa).sum(1) * dx) * np.exp(2j * k * d_0a))
    return abs(tot)


def focused_width_r2(wid):
    def val(w_):
        npts = max(21, min(151, int(round(w_ / 0.015)) + 1))
        s = np.linspace(-w_ / 2, w_ / 2, npts)
        dx = w_ / (npts - 1)
        return abs(tap @ (np.exp(-1j * k0 * ((-2 * ants[:, None] * s[None, :] + s[None, :] ** 2) / R_TGT)).sum(1) * dx))
    return val(wid) / val(12.0)


ref_w1 = focused_width_r1(12.0)
w_cache, w_cache_r2 = {}, {}
for wid in (0.04, 0.05, 0.10, 0.24, 0.30, 0.35, 0.40, 0.43, 0.45, 0.50, 0.60, 0.80, 0.90, 1.00, 1.20, 1.30, 1.40, 1.50, 1.60, 1.70, 2.00, 2.80, 3.00):
    w_cache[wid] = focused_width_r1(wid) / ref_w1
    w_cache_r2[wid] = focused_width_r2(wid)
    if wid in (0.04, 0.05, 0.10, 0.24, 0.35, 0.60, 0.90, 1.20):
        print(f"  width {wid:4.2f} m | R1 fullband {db20(w_cache[wid]):+5.1f} dB | R2 3.2GHz {db20(w_cache_r2[wid]):+5.1f} dB | diff {abs(db20(w_cache[wid])-db20(w_cache_r2[wid])):4.2f} dB")

# ---------------------------------------------------------------------------
# PART 3: Vertical Fresnel integral Route 1 (closed-form fresnel) vs Route 2 (trapezoid quadrature)
# ---------------------------------------------------------------------------
def col_exact(z0, z1, h, r=R_TGT):
    if z1 <= z0:
        return np.zeros_like(F, complex)
    s = 2.0 / np.sqrt((C / F) * r)
    S1, C1 = fresnel((z0 - h) * s)
    S2, C2 = fresnel((z1 - h) * s)
    return ((C2 - C1) - 1j * (S2 - S1)) / s


def col_quad(z0, z1, h, r=R_TGT):
    if z1 <= z0:
        return np.zeros_like(F, complex)
    n = max(25, int(round((z1 - z0) / 0.006)) + 1)
    z = np.linspace(z0, z1, n)
    dz = (z1 - z0) / (n - 1)
    wt = np.ones(n); wt[0] = wt[-1] = 0.5
    return np.exp(-1j * np.outer(K_F, (z - h) ** 2 / r)) @ (wt * dz)


for tag, z0, z1, h in (("1cm edge", 0.74, 0.75, 1.5), ("3cm edge", 0.73, 0.76, 2.3), ("sofa 0-0.8", 0.0, 0.8, 2.3), ("wall 0-3.5", 0.0, 3.5, 2.3)):
    c1, c2 = col_exact(z0, z1, h), col_quad(z0, z1, h)
    assert np.max(np.abs(c1 - c2)) / max(np.max(np.abs(c1)), 1e-12) < 1e-3, f"mismatch {tag}"
print("Vertical Fresnel integral Route 1 (scipy.special.fresnel) vs Route 2 (trapezoid): max rel error < 1e-3 PASS")

# ---------------------------------------------------------------------------
# PART 4: All 30 furniture types (P5.7.1-P5.7.30) + P5.9.5/P5.9.6 at 20 m
# ---------------------------------------------------------------------------
R_MAT = dict(
    P.R,
    glass8=P.slab(6.31, 0.0036 * (F / 1e9) ** 1.3394, 0.008)[0],
    glass_edge=(1 - np.sqrt(6.31 - 1j * 0.0036 * (F / 1e9) ** 1.3394 / (2 * np.pi * F * E0))) /
               (1 + np.sqrt(6.31 - 1j * 0.0036 * (F / 1e9) ** 1.3394 / (2 * np.pi * F * E0))),
    marble_edge=(1 - np.sqrt(7.074 - 1j * 0.0055 * (F / 1e9) ** 0.9262 / (2 * np.pi * F * E0))) /
                (1 + np.sqrt(7.074 - 1j * 0.0055 * (F / 1e9) ** 0.9262 / (2 * np.pi * F * E0))),
    ceramic=P.slab(6.0, 0.02, 0.012)[0],
    water=(1 - np.sqrt(77 - 10j)) / (1 + np.sqrt(77 - 10j)) * np.ones_like(F),
    cushion=P.slab(1.6, 0.005, 0.20)[0],
    acrylic=P.slab(2.6, 0.005, 0.008)[0],
)

WALL_CACHE, GATE_CACHE = {}, {}


def piece_vs_wall(mat, wid, z0, z1, h, pol="V", free_floor=3.0, gw=False, use_r2=False):
    """Focused echo at 27.1 m vs whole inner block wall (0..3.5 m) at same depth.
    If gw=True, applies 25 dB two-way 2.0 m garden wall loss to vertical portions below Z_CLEAR[h] and to the floor corner when h < 7.63 m."""
    col = col_quad if use_r2 else col_exact
    wf = w_cache_r2[wid] if use_r2 else w_cache[wid]
    gam = R_MAT[mat]
    rc = np.hypot(R_TGT, h)
    dr = rc - R_TGT
    if dr not in GATE_CACHE:
        r_gate = np.arange(-0.15, dr + 0.25, 0.015)
        GATE_CACHE[dr] = np.exp(1j * np.outer(r_gate, 2 * K_F)) * W[None, :]
    G = GATE_CACHE[dr]
    rg = fres_refl(5.24, np.arctan(h / R_TGT), pol)
    z_fc_max = free_floor * h / (R_TGT - free_floor)

    def build(g_refl, a, b, wfac):
        if gw:
            zc = Z_CLEAR[h]
            lo_hi = min(b, zc)
            hi_lo = max(a, zc)
            s_d = wfac * g_refl * (GW_AMP * col(a, lo_hi, h) + col(hi_lo, b, h))
            fc_hi = min(b, z_fc_max)
            fc_amp = GW_AMP if h < 7.63 else 1.0
            s_fc = 2.0 * rg * wfac * g_refl * fc_amp * col(a, fc_hi, 0.0, rc) * (R_TGT / rc) if fc_hi > a else 0j
        else:
            s_d = wfac * g_refl * col(a, b, h)
            fc_hi = min(b, z_fc_max)
            s_fc = 2.0 * rg * wfac * g_refl * col(a, fc_hi, 0.0, rc) * (R_TGT / rc) if fc_hi > a else 0j
        return float(np.abs(G @ (s_d + s_fc * np.exp(-2j * K_F * dr))).max())

    key = (h, pol, free_floor, gw, use_r2)
    if key not in WALL_CACHE:
        WALL_CACHE[key] = build(P.R_IN, 0.0, 3.5, 1.0)
    return db20(build(gam, z0, z1, wf) / WALL_CACHE[key])


CATALOG = [
    ("P5.7.1",  "Sofa (long 2.8x0.8)",       "sofa",        2.80, 0.00, 0.80),
    ("P5.7.2",  "Armchair (0.9x0.9)",        "sofa",        0.90, 0.00, 0.90),
    ("P5.7.3",  "Floor seating (3.0x0.45)",  "cushion",     3.00, 0.00, 0.45),
    ("P5.7.4",  "Coffee table edge (4cm)",   "wood",        1.30, 0.41, 0.45),
    ("P5.7.5",  "Dining table edge (4cm)",   "wood",        1.40, 0.72, 0.76),
    ("P5.7.6",  "Dining chair (metal)",      "metal",       0.43, 0.00, 0.90),
    ("P5.7.6w", "Dining chair (wood)",       "wood",        0.43, 0.00, 0.90),
    ("P5.7.7",  "Bed side (2.0x0.5)",        "mattress",    2.00, 0.00, 0.50),
    ("P5.7.8",  "Bunk upper (2.0, 1.4-1.6)", "mattress",    2.00, 1.40, 1.60),
    ("P5.7.9",  "Cot slats (0.24x0.6)",      "wood",        0.24, 0.30, 0.90),
    ("P5.7.10", "Bedside table (0.5x0.55)",  "chipboard",   0.50, 0.00, 0.55),
    ("P5.7.11", "Wardrobe (1.6x2.2)",        "chipboard",   1.60, 0.00, 2.20),
    ("P5.7.12", "Chest drawers (1.0x0.9)",   "chipboard",   1.00, 0.00, 0.90),
    ("P5.7.13", "Desk top edge (3cm)",       "wood",        1.20, 0.72, 0.75),
    ("P5.7.14", "Office chair back",         "chipboard",   0.45, 0.50, 1.00),
    ("P5.7.15", "Bookcase (1.6x2.0)",        "wood",        1.60, 0.00, 2.00),
    ("P5.7.16", "TV screen (1.5, 1.0-1.8)",  "metal",       1.50, 1.00, 1.80),
    ("P5.7.17", "Fridge (0.8x1.8)",          "metal",       0.80, 0.00, 1.80),
    ("P5.7.18", "Oven front (0.6x0.9)",      "metal",       0.60, 0.00, 0.90),
    ("P5.7.19", "Washer (0.6x0.85)",         "metal",       0.60, 0.00, 0.85),
    ("P5.7.20", "Kitchen base (3.0x0.9)",    "chipboard",   3.00, 0.00, 0.90),
    ("P5.7.20u","Kitchen wall (3.0,1.45-2.15)","chipboard", 3.00, 1.45, 2.15),
    ("P5.7.21", "Kitchen island marble",     "marble",      2.00, 0.00, 0.90),
    ("P5.7.22", "Steel sink bowl (0.8)",     "metal",       0.80, 0.75, 0.90),
    ("P5.7.23", "Bathtub acrylic empty",     "acrylic",     1.70, 0.00, 0.55),
    ("P5.7.23w","Bathtub full of water",     "water",       1.70, 0.10, 0.50),
    ("P5.7.24", "Shower glass (0.9x2.0)",    "glass8",      0.90, 0.00, 2.00),
    ("P5.7.25", "Toilet ceramic box",        "ceramic",     0.40, 0.00, 0.80),
    ("P5.7.26", "Water heater (0.45,1.8-2.4)","metal",      0.45, 1.80, 2.40),
    ("P5.7.27", "Mirror (1.2, 0.3-2.0)",     "metal",       1.20, 0.30, 2.00),
    ("P5.7.29", "Lamp pole (4cm, 0-1.6)",    "metal",       0.04, 0.00, 1.60),
    ("P5.7.30", "Plant pot wet soil",        "water",       0.35, 0.00, 0.40),
    ("P5.9.5",  "Glass top edge (1cm)",      "glass_edge",  1.20, 0.74, 0.75),
    ("P5.9.6",  "Marble top edge (3cm)",     "marble_edge", 1.20, 0.73, 0.76),
]

inner_vs_outer_db = 20 * np.log10(R_FAC / R_TGT) + 2 * db20(np.sqrt(np.mean(np.abs(P.T_OUT) ** 2))) + db20(np.sqrt(np.mean(np.abs(P.R_IN) ** 2)) / np.sqrt(np.mean(np.abs(P.R_OUT) ** 2)))
print(f"\nInner block wall at 27.1 m vs outer facade at 22.1 m (no garden wall): {inner_vs_outer_db:.1f} dB")
print("\n=== PART 4: 20 m FOCUSED ECHO vs INNER BLOCK WALL AT 27.1 m (V pol, 3 m free floor) ===")
print("Open = no garden-wall penalty (applies to low rows where both pass GW, or open yard); GW = 2.0 m garden wall (-25 dB below z_clear); vsFac = GW 2.3/2.8 vs outer facade")
print(f"{'ID':8s} {'Piece':28s} | {'Open 1.2/1.5':>12s} | {'Open 2.3/2.8':>12s} | {'GW 2.3/2.8':>12s} | {'vsFac 2.3/2.8':>13s}")
for pid, name, mat, wid, z0, z1 in CATALOG:
    o12 = piece_vs_wall(mat, wid, z0, z1, 1.2, "V", 3.0, gw=False)
    o15 = piece_vs_wall(mat, wid, z0, z1, 1.5, "V", 3.0, gw=False)
    o23 = piece_vs_wall(mat, wid, z0, z1, 2.3, "V", 3.0, gw=False)
    o28 = piece_vs_wall(mat, wid, z0, z1, 2.8, "V", 3.0, gw=False)
    g23 = piece_vs_wall(mat, wid, z0, z1, 2.3, "V", 3.0, gw=True)
    g28 = piece_vs_wall(mat, wid, z0, z1, 2.8, "V", 3.0, gw=True)
    f23, f28 = g23 + inner_vs_outer_db, g28 + inner_vs_outer_db
    print(f"{pid:8s} {name:28s} | {o12:+5.1f} /{o15:+5.1f} | {o23:+5.1f} /{o28:+5.1f} | {g23:+5.1f} /{g28:+5.1f} | {f23:+6.1f}/{f28:+6.1f}")

# Closed-form Route 2 analytical check for thin horizontal edges: 20 log10(dz / sqrt(lam*R/2)) + |R_mat| - |R_in|
r_in_db = db20(np.sqrt(np.mean(np.abs(P.R_IN) ** 2)))
print("\nClosed-form Route 2 thin-edge check (no floor corner, no GW, vs inner block wall):")
for pid, dz, mat in (("P5.9.5 1cm glass", 0.01, "glass_edge"), ("P5.9.6 3cm marble", 0.03, "marble_edge"),
                     ("P5.7.4/5 4cm wood", 0.04, "wood"), ("P5.7.13 3cm wood", 0.03, "wood")):
    rm = db20(np.sqrt(np.mean(np.abs(R_MAT[mat]) ** 2)))
    cf = db20(dz / np.sqrt(LAM * R_TGT / 2.0)) + (rm - r_in_db)
    print(f"  {pid:20s}: closed-form {cf:+5.1f} dB (|R| {rm:+5.1f} vs block {r_in_db:+5.1f}, dz/w_fres {db20(dz / np.sqrt(LAM * R_TGT / 2.0)):+5.1f} dB)")

# Spot-check Route 2 (trapezoid + 3.2 GHz paraxial width) on 6 key items
print("\nRoute 2 spot-check (gw=True, h=2.3 m):")
for pid, name, mat, wid, z0, z1 in [c for c in CATALOG if c[0] in ("P5.7.1", "P5.7.4", "P5.7.17", "P5.7.27", "P5.7.29", "P5.9.5")]:
    v1 = piece_vs_wall(mat, wid, z0, z1, 2.3, "V", 3.0, gw=True, use_r2=False)
    v2 = piece_vs_wall(mat, wid, z0, z1, 2.3, "V", 3.0, gw=True, use_r2=True)
    print(f"  {pid:8s} R1 {v1:+6.1f} vs R2 {v2:+6.1f} dB (diff {abs(v1-v2):.2f} dB)")

# ---------------------------------------------------------------------------
# PART 5: P5.9.16 Upright dihedral corner at 27.1 m (exact 2-route coherent backprojection)
# ---------------------------------------------------------------------------
print("\n=== PART 5: P5.9.16 UPRIGHT DIHEDRAL CORNER AT 27.1 m (2 ROUTES, COHERENT BACKPROJECTION) ===")
er_blk = 5.24
r_wall0 = abs(fres_refl(er_blk, np.pi / 2, "H"))
w_fres = np.sqrt(LAM * R_TGT / 2.0)

for label, d_side, z1, is_metal, er_side in (("Metal fridge side (0.8m deep, 1.8m high)", 0.8, 1.8, True, None),
                                             ("Chipboard wardrobe side (0.6m deep, 2.2m high)", 0.6, 2.2, False, 2.58)):
    print(f"-- {label} --")
    for L_walk in (12.0, 20.0):
        xa_all = np.linspace(-L_walk / 2, L_walk / 2, 401)
        dx_a = xa_all[1] - xa_all[0]
        tp_all = np.cos(np.pi / 2 * np.abs(xa_all) / (L_walk / 2)) ** 2
        Ra_all = np.hypot(xa_all, R_TGT)
        # Route 1: direct numerical coherent backprojection integral for flat wall vs dihedral corner (one side xa >= 0)
        I_wall_num = abs(np.sum(tp_all * np.exp(2j * k0 * (Ra_all - R_TGT))) * dx_a) * r_wall0 * w_fres / (LAM * R_TGT ** 2)
        # Route 2: stationary-phase analytic denominator = r_wall0 / (2 * R_TGT)
        I_wall_ana = r_wall0 / (2.0 * R_TGT)
        assert abs(db20(I_wall_num / I_wall_ana)) < 0.2, f"wall foc mismatch {db20(I_wall_num / I_wall_ana)}"
        pos = xa_all >= 0
        xa_p, tp_p, Ra_p = xa_all[pos], tp_all[pos], Ra_all[pos]
        phi_p = np.arctan(xa_p / R_TGT)
        for pol_ant, pol_fres in (("V", "H"), ("H", "V")):
            r_w = np.abs(fres_refl(er_blk, np.pi / 2 - phi_p, pol_fres))
            r_p = np.ones_like(phi_p) if is_metal else np.abs(fres_refl(er_side, phi_p, pol_fres))
            I_dih_num = np.sum(tp_p * (2.0 * d_side * np.sin(phi_p)) * (r_w * r_p) / (LAM * Ra_p ** 2)) * dx_a
            # Route 2: closed-form small-angle integral int_0^{L/2} cos^2(pi x / L) * (x / R) dx = (L/2)^2 / R * (1/4 - 1/pi^2)
            # weighted by mean r_w*r_p
            r_mid = float(np.mean(r_w * r_p))
            I_dih_ana = 2.0 * d_side * ((L_walk / 2) ** 2 / R_TGT) * (0.25 - 1.0 / np.pi ** 2) * r_mid / (LAM * R_TGT ** 2)
            vals = []
            for h in (1.5, 2.3):
                hr = abs(col_exact(0.0, z1, h)[200]) / abs(col_exact(0.0, 3.5, h)[200])
                v_r1 = db20((I_dih_num * hr) / I_wall_num)
                v_r2 = db20((I_dih_ana * hr) / I_wall_ana)
                vals.append(f"h={h}m: R1 {v_r1:+5.1f} (R2 {v_r2:+5.1f}) dB")
            print(f"  walk {L_walk:2.0f}m {pol_ant}-ant | " + " | ".join(vals))

# Single-antenna dihedral vs flat wall at phi=10, 20 deg (both routes)
for phi_deg in (10, 20):
    phi = np.radians(phi_deg)
    w_eff = 2.0 * 0.8 * np.sin(phi)
    rw = abs(fres_refl(er_blk, np.pi / 2 - phi, "H"))
    hr15 = abs(col_exact(0.0, 1.8, 1.5)[200]) / abs(col_exact(0.0, 3.5, 1.5)[200])
    s1 = db20((w_eff / w_fres) * hr15 * (rw / r_wall0))
    sig_d = 4 * np.pi * (w_eff * abs(col_exact(0.0, 1.8, 1.5)[200])) ** 2 / LAM ** 2 * rw ** 2
    sig_w = 4 * np.pi * (w_fres * abs(col_exact(0.0, 3.5, 1.5)[200])) ** 2 / LAM ** 2 * r_wall0 ** 2
    s2 = db10(sig_d / sig_w)
    assert abs(s1 - s2) < 1e-9
    print(f"  Single-antenna fridge corner h=1.5m phi={phi_deg} deg: {s1:+5.1f} dB vs square-on block wall (R1==R2)")

# ---------------------------------------------------------------------------
# PART 6: P5.9.14 Floor gap, P5.8.2 Turned face, P5.8.4 Box depth, Disk tally
# ---------------------------------------------------------------------------
print("\n=== PART 6: P5.9.14 / P5.8.2 / P5.8.4 / DISK CHECK ===")
for span, label in ((0.5, "pole 2.3-2.8m"), (1.6, "rows 1.2-2.8m"), (3.7, "drone 2.3-6.0m")):
    print(f"  Height cell ({label}): {LAM * R_TGT / (2 * span):.2f} m")
for L_walk in (12.0, 20.0):
    print(f"  Walk {L_walk:.0f} m at R={R_TGT} m: max specular turn +/-{np.degrees(np.arctan((L_walk / 2) / R_TGT)):.1f} deg")
for th in (15, 20, 30, 45):
    print(f"  Turn {th} deg: specular flash at {R_TGT * np.tan(np.radians(th)):.1f} m along street")
for W_face in (1.0, 2.0):
    bw1 = 2 * np.degrees(np.arcsin(0.4429 * LAM / (2 * W_face)))
    ths = np.linspace(0, 10, 10001)
    bw2 = 2 * ths[np.argmin(np.abs(np.abs(np.sinc(2 * W_face * np.sin(np.radians(ths)) / LAM)) - 1 / np.sqrt(2)))]
    assert abs(bw1 - bw2) < 0.02
    print(f"  Flat face W={W_face:.1f} m two-way 3 dB width: {bw1:.2f} deg (R2 {bw2:.2f} deg)")
for mat_n in ("chipboard", "wood", "sofa", "metal"):
    t_two = 2 * db20(np.sqrt(np.mean(P.T[mat_n] ** 2)))
    print(f"  P5.8.4 {mat_n:10s} empty-box back vs front face (2-way through front): {t_two:+.1f} dB")

u_txt = open("docs/debate/agents/bat/unpaired_out.txt").read()
counts = {"fridge": [0, 0], "washer": [0, 0], "chair_metal": [0, 0]}
for line in u_txt.splitlines():
    s = line.strip()
    for k in counts:
        if s.startswith(k) and "depth" in s:
            counts[k][1] += 1
            if s.endswith("seen"):
                counts[k][0] += 1
print(f"unpaired_out.txt (G501-G505 street pole): {counts}, total {sum(v[0] for v in counts.values())}/{sum(v[1] for v in counts.values())}")
print(f"Done in {time.time() - t0:.2f} s")
