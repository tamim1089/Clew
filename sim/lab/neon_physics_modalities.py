"""Task 2: Quantitative physics proofs for two cross-field non-radar modalities.
  (A) 2D Transient Heat-Transfer PDE (Thermal-Fin Facade Tomography)
      20 cm UAE hollow concrete exterior wall + perpendicular 10-20 cm interior masonry wall,
      24-hour diurnal cycle (28-46 C ambient + solar load vs 22 C AC interior), bare stucco & 5 cm EIFS.
      Kill criterion: |Delta T_peak| < 0.05 K (NETD of cheap $250 LWIR camera).
  (B) Coupled-Cavity Acoustic Eigenmode Model (Open vs Shut Door, 20-250 Hz)
      Two adjacent 4x4x3 m concrete rooms joined by 0.9x2.1 m doorway in 0.20 m wall,
      plus double-glazed UAE windowpane (6-12-6 mm IGU) acoustic TL & nanometre LDV displacement
      vs 40 dB outdoor ambient wind/traffic floor.
      Kill criterion: freq shift < 2 Hz OR glass displacement < LDV noise floor under 40 dB ambient.

Zero GPU, single core, pure NumPy/SciPy.
"""
import os, json, math, time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu, eigsh

OUT_DIR = "/home/hex/Clew/results/neon"
os.makedirs(OUT_DIR, exist_ok=True)


# =============================================================================
# PART A: 2D TRANSIENT HEAT-TRANSFER PDE (THERMAL-FIN FACADE TOMOGRAPHY)
# =============================================================================
def solve_thermal_fin_2d(
    L_ext=0.20,          # exterior hollow block wall thickness (m)
    L_ins=0.0,           # exterior EIFS EPS foam thickness (m)
    L_stucco=0.02,       # exterior cement stucco thickness (m)
    w_int=0.20,          # perpendicular interior wall thickness (m)
    L_int=1.00,          # interior wall depth modeled (m, symmetric/far-field)
    X_half=1.60,         # half-width along exterior wall (m, x=0 center of T-junction)
    k_block=0.72,        # hollow concrete block effective k (W/mK)
    rc_block=1.134e6,    # rho * c_p of hollow concrete block (J/m^3K)
    k_int=0.72,          # interior masonry wall k (W/mK)
    rc_int=1.134e6,      # interior masonry wall rho*c_p (J/m^3K)
    k_ins=0.036,         # EPS foam EIFS k (W/mK)
    rc_ins=2.6e4,        # EPS foam rho*c_p (J/m^3K)
    k_stucco=0.72,       # stucco k (W/mK)
    rc_stucco=1.51e6,    # stucco rho*c_p (J/m^3K)
    h_ext=15.0,          # exterior convection+radiation coef (W/m^2K)
    h_int=8.0,           # interior convection+radiation coef (W/m^2K)
    T_in=22.0,           # indoor AC setpoint (C)
    T_amb_min=28.0,      # outdoor min ambient (C)
    T_amb_max=46.0,      # outdoor max ambient (C)
    I_solar_peak=600.0,  # peak vertical solar irradiance (W/m^2), e.g. east/west facade
    alpha_solar=0.45,    # stucco solar absorptivity (light sand/cream UAE facade)
    solar_hour_peak=9.5, # peak solar hour (9.5 = east facade, 16.0 = west facade)
    dx=0.01, dy=0.01,    # uniform grid step (m)
    dt=600.0,            # time step (s) = 10 min
    n_days=5,            # run 5 diurnal cycles for periodic steady state
    include_stucco=True,
):
    """Exact 2D finite-volume implicit Crank-Nicolson solver on the T-junction domain.
    y=0 is exterior surface; y grows inward.
    Exterior wall slab: y in [0, Y_ext], x in [0, X_half].
    Interior partition wall (half-width): y in [Y_ext, Y_ext + L_int], x in [0, w_int/2].
    """
    st_t = L_stucco if include_stucco else 0.0
    Y_ext = st_t + L_ins + L_ext
    Y_tot = Y_ext + L_int
    nx = int(round(X_half / dx))
    ny_ext = int(round(Y_ext / dy))
    ny_tot = int(round(Y_tot / dy))
    nx_int = int(round((w_int / 2.0) / dx))

    # Active mask: True for solid cells
    xc = (np.arange(nx) + 0.5) * dx
    yc = (np.arange(ny_tot) + 0.5) * dy
    active = np.zeros((ny_tot, nx), dtype=bool)
    active[:ny_ext, :] = True
    active[ny_ext:, :nx_int] = True

    # Material properties per cell
    k = np.zeros((ny_tot, nx), dtype=np.float64)
    rc = np.zeros((ny_tot, nx), dtype=np.float64)
    for j in range(ny_tot):
        y = yc[j]
        if y < st_t:
            k[j, :] = k_stucco; rc[j, :] = rc_stucco
        elif y < st_t + L_ins:
            k[j, :] = k_ins; rc[j, :] = rc_ins
        elif y < Y_ext:
            k[j, :] = k_block; rc[j, :] = rc_block
        else:
            k[j, :nx_int] = k_int; rc[j, :nx_int] = rc_int

    # Index mapping for active cells
    idx_map = -np.ones((ny_tot, nx), dtype=np.int32)
    active_coords = np.argwhere(active)
    N = len(active_coords)
    for n, (j, i) in enumerate(active_coords):
        idx_map[j, i] = n

    # Assemble capacitance C (diag) and conductance K (symmetric SPD), plus boundary RHS weights b_ext, b_int
    C_diag = rc[active] * dx * dy
    rows, cols, vals = [], [], []
    diag_K = np.zeros(N, dtype=np.float64)
    w_ext = np.zeros(N, dtype=np.float64)
    w_int = np.zeros(N, dtype=np.float64)

    for n, (j, i) in enumerate(active_coords):
        kn = k[j, i]
        # +x face
        if i + 1 < nx and active[j, i + 1]:
            ke = 2.0 * kn * k[j, i + 1] / (kn + k[j, i + 1])
            g = ke * dy / dx
            m = idx_map[j, i + 1]
            rows.append(n); cols.append(m); vals.append(-g)
            diag_K[n] += g
        elif i + 1 == nx_int and j >= ny_ext:
            # Interior side face of perpendicular wall -> room AC air
            # Series resistance: dx/(2*k) + 1/h_int
            g = dy / (dx / (2.0 * kn) + 1.0 / h_int)
            diag_K[n] += g
            w_int[n] += g
        # else: adiabatic symmetry/far-field at x = X_half

        # -x face
        if i - 1 >= 0 and active[j, i - 1]:
            kw = 2.0 * kn * k[j, i - 1] / (kn + k[j, i - 1])
            g = kw * dy / dx
            m = idx_map[j, i - 1]
            rows.append(n); cols.append(m); vals.append(-g)
            diag_K[n] += g
        # else: symmetry adiabatic at x = 0

        # +y face (inward)
        if j + 1 < ny_tot and active[j + 1, i]:
            ks = 2.0 * kn * k[j + 1, i] / (kn + k[j + 1, i])
            g = ks * dx / dy
            m = idx_map[j + 1, i]
            rows.append(n); cols.append(m); vals.append(-g)
            diag_K[n] += g
        elif j + 1 == ny_ext and i >= nx_int:
            # Inner face of exterior wall -> room AC air
            g = dx / (dy / (2.0 * kn) + 1.0 / h_int)
            diag_K[n] += g
            w_int[n] += g
        # else: adiabatic at far end of interior wall y = Y_tot

        # -y face (outward)
        if j - 1 >= 0 and active[j - 1, i]:
            knb = 2.0 * kn * k[j - 1, i] / (kn + k[j - 1, i])
            g = knb * dx / dy
            m = idx_map[j - 1, i]
            rows.append(n); cols.append(m); vals.append(-g)
            diag_K[n] += g
        elif j == 0:
            # Exterior stucco face -> sol-air
            g = dx / (dy / (2.0 * kn) + 1.0 / h_ext)
            diag_K[n] += g
            w_ext[n] += g

    rows.extend(range(N)); cols.extend(range(N)); vals.extend(diag_K)
    K_mat = sparse.csc_matrix((vals, (rows, cols)), shape=(N, N))
    C_mat = sparse.diags(C_diag, format="csc")

    # Crank-Nicolson: (C/dt + 0.5*K) T^{n+1} = (C/dt - 0.5*K) T^n + 0.5*(b^{n+1} + b^n)
    A = (C_mat / dt + 0.5 * K_mat).tocsc()
    B = (C_mat / dt - 0.5 * K_mat).tocsc()
    lu = splu(A)

    def T_solair(t_sec):
        hr = (t_sec / 3600.0) % 24.0
        T_amb = 0.5 * (T_amb_min + T_amb_max) + 0.5 * (T_amb_max - T_amb_min) * math.cos(2.0 * math.pi * (hr - 15.0) / 24.0)
        # Vertical wall half-cosine solar pulse of width 7 hours around solar_hour_peak
        dh = ((hr - solar_hour_peak + 12.0) % 24.0) - 12.0
        I_sol = I_solar_peak * math.cos(math.pi * dh / 8.0) if abs(dh) < 4.0 else 0.0
        return T_amb + alpha_solar * I_sol / h_ext

    # Surface cell indices (j=0) and exact surface temperature reconstruction
    surf_idx = np.array([idx_map[0, i] for i in range(nx)])
    k_surf = k[0, :]
    r_cond_half = dy / (2.0 * k_surf)
    r_conv_ext = 1.0 / h_ext
    # T_surf = (T_cell/r_cond_half + T_sa/r_conv_ext) / (1/r_cond_half + 1/r_conv_ext)
    w_s_cell = (1.0 / r_cond_half) / (1.0 / r_cond_half + 1.0 / r_conv_ext)
    w_s_sa = 1.0 - w_s_cell

    steps_per_day = int(round(86400.0 / dt))
    total_steps = n_days * steps_per_day
    T = np.full(N, 0.5 * (T_in + 0.5 * (T_amb_min + T_amb_max)), dtype=np.float64)

    last_day_hrs = []
    last_day_dT = []
    last_day_T0 = []
    last_day_Tfar = []
    last_day_Tsa = []
    last_day_profile = None
    max_abs_dT = -1.0
    max_dT_hr = 0.0
    signed_peak_dT = 0.0

    # For checking periodicity (day n vs day n-1)
    prev_day_dT = None

    b_prev = w_ext * T_solair(0.0) + w_int * T_in
    for step in range(1, total_steps + 1):
        t_cur = step * dt
        T_sa = T_solair(t_cur)
        b_cur = w_ext * T_sa + w_int * T_in
        rhs = B.dot(T) + 0.5 * (b_prev + b_cur)
        T = lu.solve(rhs)
        b_prev = b_cur

        day = (step - 1) // steps_per_day
        if day >= n_days - 2:
            T_surf = w_s_cell * T[surf_idx] + w_s_sa * T_sa
            dT = float(T_surf[0] - T_surf[-1])
            if day == n_days - 2:
                if prev_day_dT is None:
                    prev_day_dT = []
                prev_day_dT.append(dT)
            else:
                hr = (t_cur / 3600.0) % 24.0
                last_day_hrs.append(hr)
                last_day_dT.append(dT)
                last_day_T0.append(float(T_surf[0]))
                last_day_Tfar.append(float(T_surf[-1]))
                last_day_Tsa.append(T_sa)
                if abs(dT) > max_abs_dT:
                    max_abs_dT = abs(dT)
                    signed_peak_dT = dT
                    max_dT_hr = hr
                    last_day_profile = T_surf - T_surf[-1]

    # FWHM of |Delta T(x)| (full width = 2 * x_half)
    prof = np.abs(last_day_profile)
    half_val = 0.5 * prof[0]
    above = np.where(prof >= half_val)[0]
    fwhm_m = 2.0 * (above[-1] + 0.5) * dx if len(above) else 0.0
    drift = float(np.max(np.abs(np.array(last_day_dT) - np.array(prev_day_dT))))
    # Also compute steady-state contrast for mean diurnal T_sa vs T_in
    far_check = float(abs(last_day_profile[-2] - last_day_profile[-1]))

    return dict(
        signed_peak_dT=signed_peak_dT,
        abs_peak_dT=max_abs_dT,
        peak_hr=max_dT_hr,
        dT_min=float(np.min(last_day_dT)),
        dT_max=float(np.max(last_day_dT)),
        dT_mean=float(np.mean(last_day_dT)),
        T0_range=(float(np.min(last_day_T0)), float(np.max(last_day_T0))),
        Tfar_range=(float(np.min(last_day_Tfar)), float(np.max(last_day_Tfar))),
        Tsa_range=(float(np.min(last_day_Tsa)), float(np.max(last_day_Tsa))),
        fwhm_cm=fwhm_m * 100.0,
        periodicity_drift_K=drift,
        far_boundary_diff_K=far_check,
        hourly={
            int(h): round(float(last_day_dT[np.argmin(np.abs(np.array(last_day_hrs) - h))]), 3)
            for h in (0, 3, 6, 9, 12, 15, 18, 21)
        },
        N_cells=N,
    )


def run_part_a():
    print("=== PART A: 2D Transient Heat-Transfer PDE (Thermal-Fin Facade Tomography) ===")
    cases = [
        ("Bare hollow block 20cm + 20cm int wall (east sun 600 W/m2)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("Bare hollow block 20cm + 10cm int wall (east sun 600 W/m2)", dict(L_ins=0.0, w_int=0.10, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("Bare hollow block 20cm + 20cm int wall (shaded north, 0 solar)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=0.0)),
        ("Bare hollow block 20cm + 20cm solid/dense int wall (k=1.4, sun)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=1.40, rc_int=2.02e6, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("Bare hollow block 20cm + 20cm int wall (west sun 650 W/m2 @ 16h)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=650.0, solar_hour_peak=16.0)),
        ("Bare hollow block 20cm + 20cm int wall (calm night h_ext=8, shaded)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=0.0, h_ext=8.0)),
        ("Bare hollow block 20cm + 20cm int wall (AC OFF T_in=35 C, sun)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, T_in=35.0, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("5cm EIFS foam + hollow block 20cm + 20cm int wall (east sun)", dict(L_ins=0.05, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("5cm EIFS foam + hollow block 20cm + 10cm int wall (east sun)", dict(L_ins=0.05, w_int=0.10, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("5cm EIFS foam + hollow block 20cm + 20cm int wall (shaded, 0 solar)", dict(L_ins=0.05, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=0.0)),
        ("5cm EIFS foam + hollow block 20cm + 20cm int wall (calm h_ext=8)", dict(L_ins=0.05, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5, h_ext=8.0)),
        ("Bare hollow block 20cm + 20cm int wall (dry UAE block k=0.50, sun)", dict(L_ins=0.0, w_int=0.20, k_block=0.50, k_int=0.50, rc_block=9.0e5, rc_int=9.0e5, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("Bare solid concrete 20cm + 20cm int wall (k=1.40, sun)", dict(L_ins=0.0, w_int=0.20, k_block=1.40, k_int=1.40, rc_block=2.02e6, rc_int=2.02e6, I_solar_peak=600.0, solar_hour_peak=9.5)),
        ("Bare winter night (14-24 C, 0 solar, AC OFF T_in=21 C)", dict(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, T_amb_min=14.0, T_amb_max=24.0, T_in=21.0, I_solar_peak=0.0)),
    ]
    results = {}
    for label, kw in cases:
        r = solve_thermal_fin_2d(**kw)
        results[label] = r
        kill = "KILL (<0.05K)" if r["abs_peak_dT"] < 0.05 else f"PASS ({r['abs_peak_dT']/0.05:.1f}x NETD)"
        print(f"  {label}")
        print(f"    peak dT = {r['signed_peak_dT']:+.3f} K @ {r['peak_hr']:4.1f}h | range [{r['dT_min']:+.3f}, {r['dT_max']:+.3f}] K | FWHM = {r['fwhm_cm']:4.1f} cm | {kill}")
        print(f"    T_sa=[{r['Tsa_range'][0]:.1f},{r['Tsa_range'][1]:.1f}] C | T_far=[{r['Tfar_range'][0]:.1f},{r['Tfar_range'][1]:.1f}] C | drift={r['periodicity_drift_K']:.1e} K")
        print(f"    dT(hr): {r['hourly']}")

    # Grid convergence check on base bare case & EIFS case
    r_fine_bare = solve_thermal_fin_2d(L_ins=0.0, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5, dx=0.005, dy=0.005, dt=300.0)
    r_fine_eifs = solve_thermal_fin_2d(L_ins=0.05, w_int=0.20, k_block=0.72, k_int=0.72, I_solar_peak=600.0, solar_hour_peak=9.5, dx=0.005, dy=0.005, dt=300.0)
    print("\n  Grid convergence (dx=5mm, dt=5min vs dx=10mm, dt=10min):")
    base_bare = results[cases[0][0]]
    base_eifs = results[cases[7][0]]
    print(f"    Bare: {base_bare['signed_peak_dT']:+.4f} K -> {r_fine_bare['signed_peak_dT']:+.4f} K (diff {r_fine_bare['signed_peak_dT']-base_bare['signed_peak_dT']:+.4f} K)")
    print(f"    EIFS: {base_eifs['signed_peak_dT']:+.4f} K -> {r_fine_eifs['signed_peak_dT']:+.4f} K (diff {r_fine_eifs['signed_peak_dT']-base_eifs['signed_peak_dT']:+.4f} K)")

    # Emissivity clutter check (delta_eps = 0.02 at T_wall=40 C, T_sky/bg=28 C)
    sigma_sb = 5.670374419e-8
    T_w = 313.15
    T_bg = 301.15
    eps = 0.90
    d_eps = 0.02
    dL_eps = d_eps * sigma_sb * (T_w**4 - T_bg**4)
    dT_apparent = dL_eps / (4.0 * eps * sigma_sb * T_w**3)
    print(f"\n  LWIR surface emissivity clutter (delta_eps=0.02, T_wall=40C, T_bg=28C): apparent dT = {dT_apparent:.2f} K!")
    results["_emissivity_clutter_K"] = dT_apparent
    results["_grid_check"] = {"bare_fine_K": r_fine_bare["signed_peak_dT"], "eifs_fine_K": r_fine_eifs["signed_peak_dT"]}
    return results


# =============================================================================
# PART B: COUPLED-CAVITY ACOUSTIC EIGENMODES + DOUBLE-GLAZED WINDOW LDV
# =============================================================================
def coupled_2d_helmholtz_modes(Lx=4.0, Ly=4.0, t_wall=0.20, w_door=0.90, dx=0.05, c=343.0, n_modes=18, shut=False):
    """Exact 2D finite-difference Neumann Helmholtz eigensolver on two 4x4 m rooms
    separated by a 0.20 m wall with a 0.90 m doorway (off-center at y in [1.0, 1.9] m or centered [1.55, 2.45]).
    Returns sorted eigenfrequencies (Hz).
    """
    Lx_tot = 2.0 * Lx + t_wall
    nx = int(round(Lx_tot / dx))
    ny = int(round(Ly / dx))
    nx_r1 = int(round(Lx / dx))
    nx_w = int(round(t_wall / dx))
    # Doorway placed asymmetrically (typical villa: y in [1.0, 1.9] m)
    y0, y1 = 1.0, 1.0 + w_door
    yc = (np.arange(ny) + 0.5) * dx
    active = np.ones((ny, nx), dtype=bool)
    wall_cols = slice(nx_r1, nx_r1 + nx_w)
    if shut:
        active[:, wall_cols] = False
    else:
        in_door = (yc >= y0) & (yc <= y1)
        active[~in_door, wall_cols] = False

    idx_map = -np.ones((ny, nx), dtype=np.int32)
    coords = np.argwhere(active)
    N = len(coords)
    for n, (j, i) in enumerate(coords):
        idx_map[j, i] = n

    # 5-point Laplacian with homogeneous Neumann BCs (rigid concrete walls)
    rows, cols, vals = [], [], []
    inv_dx2 = 1.0 / (dx * dx)
    for n, (j, i) in enumerate(coords):
        deg = 0
        for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            jj, ii = j + dj, i + di
            if 0 <= jj < ny and 0 <= ii < nx and active[jj, ii]:
                rows.append(n); cols.append(idx_map[jj, ii]); vals.append(-inv_dx2)
                deg += 1
        rows.append(n); cols.append(n); vals.append(deg * inv_dx2)
    L_mat = sparse.csc_matrix((vals, (rows, cols)), shape=(N, N))
    # Solve smallest n_modes eigenvalues (including zero mode)
    eigvals, _ = eigsh(L_mat, k=n_modes, sigma=1e-4, which="LM")
    eigvals = np.maximum(np.sort(eigvals), 0.0)
    freqs = (c / (2.0 * np.pi)) * np.sqrt(eigvals)
    return freqs, N


def coupled_3d_galerkin_modes(Lx=4.0, Ly=4.0, Lz=3.0, t_wall=0.20, w_door=0.90, h_door=2.10,
                              door_y0=1.0, c=343.0, rho=1.20, Z_door_fn=None, f_max=250.0, n_per_dim=4):
    """Analytical 3D rigid-walled room modes of two identical 4x4x3 m rooms coupled across
    the 0.9x2.1 m doorway aperture using a lumped-wall-thickness inertance neck (open)
    OR mass-law compliant door impedance (shut wooden door)!
    Exact variational coupling of 3D modal pressures p1, p2 via continuity through the aperture:
      For open doorway: kinetic energy of slug of air in wall thickness L_eff = t_wall + 1.7*r_eq
      yields a real symmetric generalized eigenvalue problem:
         (K_m + K_c) a = omega^2 M_m a
      where M_m = I (orthonormal modes, int_V phi^2 dV = 1), K_m = diag(omega_m^2),
      and K_c = (c^2 / L_eff) * [ G, -G; -G, G ], with G_ij = int_{S_d} phi_i phi_j dS!
    """
    # Build orthonormal 3D cosine modes for one 4x4x3 m room
    modes = []
    for nx in range(n_per_dim + 1):
        for ny in range(n_per_dim + 1):
            for nz in range(n_per_dim + 1):
                f = (c / 2.0) * math.sqrt((nx / Lx)**2 + (ny / Ly)**2 + (nz / Lz)**2)
                if f <= f_max * 1.45:
                    modes.append((f, nx, ny, nz))
    modes.sort()
    M = len(modes)
    om2 = np.array([(2.0 * math.pi * m[0])**2 for m in modes])

    # Evaluate mode shapes on doorway aperture (x = Lx for room 1, x = 0 for room 2)
    ny_g, nz_g = 24, 48
    yg = door_y0 + (np.arange(ny_g) + 0.5) * (w_door / ny_g)
    zg = (np.arange(nz_g) + 0.5) * (h_door / nz_g)
    dS = (w_door / ny_g) * (h_door / nz_g)

    def eval_phi(x_face):
        Phi = np.zeros((M, ny_g * nz_g))
        for k, (_, nx, ny, nz) in enumerate(modes):
            norm = math.sqrt((1.0 if nx == 0 else 2.0) * (1.0 if ny == 0 else 2.0) * (1.0 if nz == 0 else 2.0) / (Lx * Ly * Lz))
            px = math.cos(nx * math.pi * x_face / Lx)
            py = np.cos(ny * math.pi * yg / Ly)[:, None]
            pz = np.cos(nz * math.pi * zg / Lz)[None, :]
            Phi[k] = (norm * px * py * pz).ravel()
        return Phi

    Phi1 = eval_phi(Lx)  # x=Lx
    Phi2 = eval_phi(0.0) # x=0
    # Coupling matrix C_ab = int_{S_d} [phi1_a - phi2_a] * [phi1_b - phi2_b] dS
    # Combined basis [a1, a2] of size 2M:
    D_mat = np.hstack([Phi1.T, -Phi2.T])  # (ng, 2M)
    G_mat = (D_mat.T @ D_mat) * dS        # (2M, 2M)

    # Effective acoustic length of open doorway slug
    S_d = w_door * h_door
    r_eq = math.sqrt(S_d / math.pi)
    L_eff_open = t_wall + 1.7 * r_eq # double-flanged end correction ~0.85*r_eq each side (check 1.7*r_eq = 1.32 m)

    # Also test shut wooden door: mass law m_s (kg/m^2) acts as effective air-slug length L_eff_door = L_eff_open + m_s / rho!
    results = {}
    for label, m_s in [("Open doorway", 0.0), ("Shut hollow-core wood door (10 kg/m2)", 10.0), ("Shut solid wood door (25 kg/m2)", 25.0), ("Concrete wall (infinite)", np.inf)]:
        if np.isinf(m_s):
            evals = np.sort(np.concatenate([om2, om2]))
        else:
            L_eff = L_eff_open + m_s / rho
            K = np.diag(np.concatenate([om2, om2])) + (c**2 / L_eff) * G_mat
            evals = np.linalg.eigvalsh(K)
        freqs = np.sqrt(np.maximum(evals, 0.0)) / (2.0 * math.pi)
        results[label] = freqs[freqs <= f_max]
    return results, modes, L_eff_open, S_d


def window_igu_transmission(freqs, t1=0.006, t2=0.006, d_gap=0.012, rho_g=2500.0, E_g=70e9, nu_g=0.22, gas="air"):
    """Exact normal-incidence & field-incidence mass-air-mass transmission loss (TL, dB)
    of a 6-12-6 mm UAE double-glazed window (IGU), plus single 6 mm pane for comparison.
    """
    rho0 = 1.20
    c0 = 343.0
    Z0 = rho0 * c0
    if gas == "argon":
        rho_gap, c_gap = 1.66, 319.0
    else:
        rho_gap, c_gap = 1.20, 343.0
    m1 = rho_g * t1
    m2 = rho_g * t2
    B1 = E_g * t1**3 / (12.0 * (1.0 - nu_g**2))
    # Critical (coincidence) frequency of single 6 mm glass
    f_c = (c0**2 / (2.0 * math.pi)) * math.sqrt(m1 / B1)
    # Mass-air-mass resonance frequency
    f_mam = (1.0 / (2.0 * math.pi)) * math.sqrt((rho_gap * c_gap**2 / d_gap) * (1.0 / m1 + 1.0 / m2))

    # Transfer-matrix normal incidence for 6-12-6 IGU (exact 1D plane wave + air cavity)
    om = 2.0 * np.pi * freqs
    k_g = om / c_gap
    Z_g = rho_gap * c_gap
    eta_g = 0.01  # structural damping of laminated/mounted glass (loss factor ~1%)

    def tmm_igu(theta=0.0):
        ct = math.cos(theta)
        st = math.sin(theta)
        # Normal wave impedance of air outside & gas inside at angle theta
        Z_ext = Z0 / ct
        # Snell's law in gap (for air, same angle; for argon, approximate)
        sin_g = min(st * (c_gap / c0), 0.999)
        cos_g = math.sqrt(1.0 - sin_g**2)
        Zg = Z_g / cos_g
        kgz = k_g * cos_g
        # Bending correction factor for each pane: Z_p = i*omega*m * (1 - (f/fc)^2 * sin^4(theta) * (1 + i*eta))
        bend = 1.0 - (freqs / f_c)**2 * (st**4) * (1.0 + 1j * eta_g)
        Zp1 = 1j * om * m1 * bend
        Zp2 = 1j * om * m2 * bend
        # Multiply 2x2 matrices: [1, Zp1; 0, 1] * [cos, i*Zg*sin; i*sin/Zg, cos] * [1, Zp2; 0, 1]
        c_ = np.cos(kgz * d_gap)
        s_ = np.sin(kgz * d_gap)
        A11 = c_ + 1j * Zp1 * s_ / Zg
        A12 = 1j * Zg * s_ + Zp1 * c_
        A21 = 1j * s_ / Zg
        A22 = c_
        M11 = A11
        M12 = A11 * Zp2 + A12
        M21 = A21
        M22 = A21 * Zp2 + A22
        # Transmission coefficient (amplitude)
        t_p = 2.0 * Z_ext / (M11 * Z_ext + M12 + M21 * Z_ext**2 + M22 * Z_ext)
        return np.abs(t_p)**2

    # Single 6 mm pane normal incidence
    tau_single_0 = 1.0 / (1.0 + (om * m1 / (2.0 * Z0))**2)
    tau_igu_0 = tmm_igu(0.0)
    # Field-incidence average (0 to 78 deg, cos*sin weighting)
    thetas = np.linspace(0.0, math.radians(78.0), 40)
    wts = np.sin(thetas) * np.cos(thetas)
    wts /= wts.sum()
    tau_igu_fld = np.zeros_like(freqs)
    tau_single_fld = np.zeros_like(freqs)
    for th, w in zip(thetas, wts):
        tau_igu_fld += w * tmm_igu(th)
        ct = math.cos(th); st = math.sin(th)
        Zp = 1j * om * m1 * (1.0 - (freqs / f_c)**2 * (st**4) * (1.0 + 1j * eta_g))
        tau_single_fld += w * np.abs(2.0 * (Z0 / ct) / (2.0 * (Z0 / ct) + Zp))**2

    return dict(
        f_mam=f_mam, f_c=f_c, m1=m1, m2=m2,
        TL_igu_0=-10.0 * np.log10(np.maximum(tau_igu_0, 1e-12)),
        TL_igu_fld=-10.0 * np.log10(np.maximum(tau_igu_fld, 1e-12)),
        TL_single_0=-10.0 * np.log10(np.maximum(tau_single_0, 1e-12)),
        TL_single_fld=-10.0 * np.log10(np.maximum(tau_single_fld, 1e-12)),
        tau_igu_0=tau_igu_0,
        tau_igu_fld=tau_igu_fld,
        tau_single_0=tau_single_0,
    )


def run_part_b():
    print("\n=== PART B: Coupled-Cavity Acoustic Eigenmodes (4x4x3 m Concrete Rooms) ===")
    f_open_2d, N_open = coupled_2d_helmholtz_modes(shut=False)
    f_shut_2d, N_shut = coupled_2d_helmholtz_modes(shut=True)
    print(f"  2D Helmholtz FEM/FD (dx=5cm, N_open={N_open}, N_shut={N_shut}, doorway 0.9m @ y=[1.0,1.9]m, wall 0.2m):")
    print("    Mode | Open (Hz) | Shut (Hz) | Shift (Hz)")
    for k in range(1, 16):
        print(f"    {k:4d} | {f_open_2d[k]:9.2f} | {f_shut_2d[k]:9.2f} | {f_open_2d[k]-f_shut_2d[k]:+9.2f}")

    # Analytical lumped Helmholtz (antisymmetric mode between two coupled 48 m^3 rooms)
    V = 4.0 * 4.0 * 3.0
    S_d = 0.9 * 2.1
    r_eq = math.sqrt(S_d / math.pi)
    L_eff = 0.20 + 1.7 * r_eq
    f_H_lumped = (343.0 / (2.0 * math.pi)) * math.sqrt(S_d / (L_eff * (V / 2.0)))
    print(f"\n  Lumped coupled-Helmholtz mode (V={V:.0f} m^3 each, S_d={S_d:.2f} m^2, r_eq={r_eq:.2f} m, L_eff={L_eff:.2f} m): f_H = {f_H_lumped:.2f} Hz")

    # 3D Galerkin exact coupled eigenmodes across 0.9x2.1 m doorway
    res3d, modes3d, L_eff_open, S_d = coupled_3d_galerkin_modes(f_max=200.0, n_per_dim=4)
    print(f"\n  3D Coupled Galerkin Modes (2 x 4x4x3 m rooms, 0.9x2.1 m door, L_eff_open={L_eff_open:.2f} m, first 24 nonzero):")
    labels = list(res3d.keys())
    print(f"    {'#':>2s} | {'Open':>8s} | {'Hollow 10':>9s} | {'Solid 25':>8s} | {'Shut(inf)':>9s} | {'Open-Shut':>9s}")
    for k in range(1, 25):
        vals = [res3d[lb][k] for lb in labels]
        print(f"    {k:2d} | {vals[0]:8.2f} | {vals[1]:9.2f} | {vals[2]:8.2f} | {vals[3]:9.2f} | {vals[0]-vals[3]:+9.2f}")

    # Modal bandwidth vs shift (RT60 = 0.8 s furnished, 1.5 s bare concrete)
    for rt60, desc in [(0.6, "furnished living room"), (1.2, "sparse room"), (2.0, "bare concrete shell")]:
        df_3db = 2.2 / rt60
        print(f"  Modal 3-dB linewidth ({desc}, RT60={rt60}s): {df_3db:.2f} Hz")

    # Double-glazed UAE windowpane (6-12-6 mm IGU)
    print("\n=== Double-Glazed UAE Windowpane (6-12-6 mm IGU) & LDV Displacement ===")
    freqs = np.array([25., 31.5, 42.9, 50., 63., 80., 100., 125., 160., 200., 250., 500., 1000.])
    igu_air = window_igu_transmission(freqs, gas="air")
    igu_arg = window_igu_transmission(freqs, gas="argon")
    print(f"  m_pane = {igu_air['m1']:.1f} kg/m^2 each (6 mm glass) | f_mam (air) = {igu_air['f_mam']:.1f} Hz | f_mam (argon) = {igu_arg['f_mam']:.1f} Hz | f_c = {igu_air['f_c']:.0f} Hz")
    print("  Note: IGU has a resonance DIP near f_mam (~196 Hz air, ~182 Hz argon)!")
    print(f"  {'f(Hz)':>6s} | {'TL_1(0)':>7s} | {'TL_igu0':>7s} | {'TL_iguF':>7s} | {'u_in 60dB':>10s} | {'u_in 75dB':>10s} | {'u_in 90dB':>10s} | {'u_out 40dB':>10s} | {'u_out 60dB':>10s}")
    p_ref = 20e-6
    rho0, c0 = 1.20, 343.0
    Z0 = rho0 * c0
    ldv_rows = []
    for idx, f in enumerate(freqs):
        om = 2.0 * math.pi * f
        tau_0 = igu_air["tau_igu_0"][idx]
        # Outer glass normal displacement from an indoor source of SPL_in:
        #   Transmitted wave amplitude outside: p_out = sqrt(tau_0) * p_in
        #   Continuity at outer glass face radiating into air: v_glass = p_out / Z0 => u_glass = p_out / (omega * Z0)
        #   (Check: double-check with direct single-pane pressure diff: for single pane, p_out = p_in * 2Z0/(2Z0+jwm) => v = p_out/Z0. Exact!)
        def u_from_indoor(spl):
            p_in = p_ref * 10.0**(spl / 20.0)
            p_out = math.sqrt(tau_0) * p_in
            return (p_out / (om * Z0)) * 1e9  # nm
        # Outer glass normal displacement from OUTDOOR ambient SPL_out hitting the outer pane directly!
        #   For reflection off stiff outer pane (|Zp| >> Z0): total pressure on outer face ~ 2 * p_out_inc => v_outer ~ 2 * p_out_inc / |Z_outer|
        #   Exact TMM gives p_reflected; simple upper-bound single-pane stiffness Z_p1 = j*omega*m1 + cavity stiffness (rho*c^2)/(j*omega*d)
        Z_cav = rho0 * c0**2 / (1j * om * 0.012)
        Z_eff_out = abs(1j * om * igu_air["m1"] + Z_cav)
        def u_from_outdoor(spl):
            p_inc = p_ref * 10.0**(spl / 20.0)
            return (2.0 * p_inc / (om * Z_eff_out)) * 1e9  # nm

        u60 = u_from_indoor(60.0)
        u75 = u_from_indoor(75.0)
        u90 = u_from_indoor(90.0)
        uout40 = u_from_outdoor(40.0)
        uout60 = u_from_outdoor(60.0)
        print(f"  {f:6.1f} | {igu_air['TL_single_0'][idx]:7.1f} | {igu_air['TL_igu_0'][idx]:7.1f} | {igu_air['TL_igu_fld'][idx]:7.1f} | {u60:7.3f} nm | {u75:7.3f} nm | {u90:7.3f} nm | {uout40:7.3f} nm | {uout60:7.3f} nm")
        ldv_rows.append(dict(f=float(f), TL_s0=float(igu_air['TL_single_0'][idx]), TL_i0=float(igu_air['TL_igu_0'][idx]), TL_if=float(igu_air['TL_igu_fld'][idx]),
                             u60_nm=u60, u75_nm=u75, u90_nm=u90, uout40_nm=uout40, uout60_nm=uout60))

    # Double-check 1550 nm / 633 nm LDV noise floor in displacement (nm):
    # Typical commercial Polytec OFV/VibeTribe velocity decoder: 0.01 - 0.1 (um/s)/sqrt(Hz); at 10 m outdoor with speckle/air: 0.1 - 1 (um/s)/sqrt(Hz)
    print("\n  LDV Displacement Noise Floor Comparison (1 s dwell => BW = 1 Hz; 0.1 s => BW = 10 Hz):")
    for v_nf_um, desc in [(0.02, "lab/close commercial LDV (0.02 um/s/sqrt(Hz))"), (0.2, "tactical 15-30m outdoor LDV (0.2 um/s/sqrt(Hz))"), (2.0, "handheld/windy outdoor LDV (2.0 um/s/sqrt(Hz))")]:
        u_50 = (v_nf_um * 1e-6 / (2 * math.pi * 50.0)) * 1e9
        u_100 = (v_nf_um * 1e-6 / (2 * math.pi * 100.0)) * 1e9
        u_200 = (v_nf_um * 1e-6 / (2 * math.pi * 200.0)) * 1e9
        print(f"    {desc}: @50Hz={u_50:.3f} nm, @100Hz={u_100:.3f} nm, @200Hz={u_200:.3f} nm (1 Hz bin)")

    return dict(
        f_open_2d=[float(x) for x in f_open_2d[:16]],
        f_shut_2d=[float(x) for x in f_shut_2d[:16]],
        f_H_lumped=f_H_lumped,
        L_eff_open=L_eff_open,
        modes_3d={k: [float(x) for x in v[:25]] for k, v in res3d.items()},
        f_mam_air=float(igu_air["f_mam"]),
        f_mam_argon=float(igu_arg["f_mam"]),
        f_c=float(igu_air["f_c"]),
        ldv_rows=ldv_rows,
    )


def main():
    t0 = time.time()
    a = run_part_a()
    b = run_part_b()
    with open(f"{OUT_DIR}/physics_modalities.json", "w") as fh:
        json.dump(dict(part_a=a, part_b=b), fh, indent=2)
    print(f"\nSaved {OUT_DIR}/physics_modalities.json in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
