"""Two-route physics & existing-20m-scan verification for open P2 rows (Gemini Neon).
Uses ONLY G501-G505 (never G401-G440 or G901-G903) and existing aimed 20 m scans on disk.
Target runtime: <10 s on 1 core."""
import os, sys, math, time, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/home/hex/Clew/sim", "/home/hex/Clew/sim/lab"]
import numpy as np

t0 = time.time()
C0 = 299792458.0
F_MID = 3.2e9
LAM = C0 / F_MID
R_OUT, T_OUT, T_IN, T_BND = -7.8, 23.7, 16.8, 21.8  # G502 hollow block dB (otter_far_rows.py)

def J_p526(v):
    """ITU-R P.526 single knife-edge diffraction loss (one-way dB)."""
    if v <= -0.78:
        return 0.0
    return 6.9 + 20.0 * math.log10(math.sqrt((v - 0.1) ** 2 + 1.0) + v - 0.1)

def sec1_marchenko():
    print("=== [1] MARCHENKO LOSS (P2.7.17) ===")
    f = F_MID; eps = 3.5; t = 0.20; L1 = T_OUT / 2.0  # 11.85 dB one-way
    # Route 1: wavelength count & Q = 8.6859 * pi / (dB/lam)
    lam_w = C0 / (f * math.sqrt(eps))
    n_lam = t / lam_w
    db_per_lam_1 = L1 / n_lam
    Q1 = 8.6858896 * math.pi / db_per_lam_1
    # Route 2: alpha (Np/m) & beta (rad/m), Q = beta / (2 * alpha)
    alpha = L1 / (8.6858896 * t)
    beta = 2.0 * math.pi * f * math.sqrt(eps) / C0
    Q2 = beta / (2.0 * alpha)
    slob_db_lam = 8.6858896 * math.pi / 63.0
    assert abs(Q1 - Q2) < 1e-6
    print(f"  Route1=Route2: lam_w={lam_w*100:.2f} cm, n_lam={n_lam:.2f}, loss={db_per_lam_1:.2f} dB/lam, Q={Q1:.2f} (Slob Q=63 -> {slob_db_lam:.2f} dB/lam, ratio={db_per_lam_1/slob_db_lam:.1f}x)")

def sec2_geometry_and_heights():
    print("=== [2] GEOMETRY: HEIGHTS, 4m WALL, 3m NEIGHBOUR, HIGH PARTS (P2.5.3, P2.8.13, P2.9.17, P2.9.18, P2.3.9, P2.3.12, P2.3.16) ===")
    # P2.5.3: G502 west copy depth vs height
    D, g, hw = 20.0, 2.49, 1.96; R0 = D + g
    for h in (2.3, 2.8, 4.5, 6.0):
        d1 = math.hypot(D + 2.0 * g, h - hw) - R0
        L = D + 2.0 * g; dz = h - hw
        d2 = g + dz**2 / (2.0 * L) - dz**4 / (8.0 * L**3)
        assert abs(d1 - d2) < 1e-4
        print(f"  P2.5.3 h={h:.1f}m: depth R1={d1:.3f}m R2={d2:.3f}m (shift from 2.3m: +{d1 - (math.hypot(L, 2.3-hw)-R0):.3f}m)")

    # P2.8.13 & P2.9.18: ITU-R P.526 clearance for <1 dB two-way (<=0.5 dB one-way) on mirrored face path (d1=20, d2=20+2g)
    # Route 1: discrete grid search
    vs = np.linspace(-0.78, 0.0, 7801)
    vr1 = float(vs[[J_p526(float(x)) <= 0.5 for x in vs]].max())
    # Route 2: closed-form inversion of 6.9 + 20 log10(sqrt((v-0.1)^2+1) + v - 0.1) = 0.5
    s = 10.0 ** ((0.5 - 6.9) / 20.0)
    vr2 = 0.1 + (s - 1.0 / s) / 2.0
    assert abs(vr1 - vr2) < 1e-3
    for freq_ghz in (1.6, 3.2, 4.8):
        lam = C0 / (freq_ghz * 1e9)
        hc = [-vr2 * math.sqrt(lam * D * (D + 2.0 * gg) / (2.0 * (2.0 * D + 2.0 * gg))) for gg in (1.82, 3.70)]
        print(f"  ITU-R P.526 <1dB 2-way (vr={vr2:.3f}, R1={vr1:.3f}) {freq_ghz:.1f} GHz (g=1.82..3.70m): {hc[0]:.2f}..{hc[1]:.2f} m")

    # P2.9.18: 4.0 m garden wall
    hw4 = 4.0; g_e = 2.08
    h_need_1 = hw4 + (hw4 - 1.5) * D / (g_e + 5.0)
    frac = D / (D + g_e + 5.0)
    h_need_2 = (hw4 - 1.5 * frac) / (1.0 - frac)
    assert abs(h_need_1 - h_need_2) < 1e-9
    z_face_45 = 4.5 - (4.5 - 4.0) * (D + g_e) / D
    z_5m_45 = 4.5 - (4.5 - 4.0) * (D + g_e + 5.0) / D
    print(f"  P2.9.18 4m wall: <1dB clear @1.6GHz needs {4.0+0.73:.2f}m; 1.5m target 5m in needs drone h={h_need_1:.2f}m (R2={h_need_2:.2f}m); from 4.5m ray hits face at z={z_face_45:.2f}m, 5m in at z={z_5m_45:.2f}m")

    # P2.9.17: neighbour 3m past 2m garden wall (5m house-to-house), height 7.5m, radar 22m from face
    h_nb_1 = 1.2 + (7.5 - 1.2) * 22.0 / 5.0
    ang_1 = math.degrees(math.atan2(7.5 - 1.2, 5.0))
    h_nb_2 = 7.5 + math.tan(math.radians(ang_1)) * 17.0
    assert abs(h_nb_1 - h_nb_2) < 1e-9
    print(f"  P2.9.17 3m neighbour (5m gap, 7.5m roof): drone alt={h_nb_1:.2f}m (R2={h_nb_2:.2f}m), down angle={ang_1:.1f} deg; through 2 outer walls={2*T_OUT:.1f} dB (vs 44 dB 1uW margin)")

    # P2.3.9 Balcony rail, P2.3.12 Cornice, P2.3.16 Facade vs roof dish
    for R_test in (21.82, 22.08):
        balc = [math.hypot(R_test - 0.5, zb - ha) - R_test for zb in (3.5, 4.5) for ha in (2.3, 2.8, 6.0, 10.0)]
        corn_pole = [math.hypot(R_test, zc - ha) - R_test for zc in (0.0, 3.5, 7.0, 8.0) for ha in (2.3, 2.8, 4.5, 6.0)]
        corn_10 = math.hypot(R_test, 2.0 - 10.0) - R_test
        dish_fac = [(ha, math.hypot(R_test - 0.3, 4.0 - ha) - R_test) for ha in (2.3, 2.8, 6.0, 8.0, 10.0)]
        dish_roof = math.hypot(R_test + 2.0, 7.5 - 2.5) - R_test
        d_c2 = 6.0**2 / (2.0 * R_test) - 6.0**4 / (8.0 * R_test**3)
        assert abs(max(corn_pole) - d_c2) < 1e-3
        print(f"  R0={R_test:.2f}m | P2.3.9 balc(0.5m out,3.5-4.5m,h=2.3-10m): [{min(balc):+.2f},{max(balc):+.2f}]m | P2.3.12 cornice(<=8m,h=2.3-6m): max {max(corn_pole):.2f}m (h=10m->2m:{corn_10:.2f}m) | P2.3.16 dish_fac: {[(h,round(d,2)) for h,d in dish_fac]} roof(2m back,7.5m):+{dish_roof:.2f}m")

def sec3_garden_objects():
    print("=== [3] GARDEN OBJECTS (P2.2.8, P2.2.10, P2.2.11, P2.2.15, P2.2.16, P2.2.17, P2.2.18, P2.3.15) ===")
    D, g, W = 20.0, 2.08, 1.96; R0 = D + g
    patch = math.sqrt(2.0 * LAM * R0)
    fg1 = 20.0 * math.log10(12.0 / patch)
    fg2 = 10.0 * math.log10(144.0 / (2.0 * LAM * R0))
    assert abs(fg1 - fg2) < 1e-9
    z_sight_f = 2.8 - (2.8 - 1.96) * (20.0 + 1.82) / 20.0
    print(f"  Patch={patch:.2f}m, focus_gain(12m walk)={fg1:.1f}dB (R2={fg2:.1f}), sightline@face(2.8m pole, front): {z_sight_f:.2f}m")
    def cyl(a, r): return 10.0 * math.log10(a / (r + a))
    def flat(area, r): return min(0.0, 20.0 * math.log10(area / (LAM * r)))
    objs = [
        ("P2.2.8 furn 1m2 0.5m", 0.0, flat(1.0, R0), 0.5),
        ("P2.2.10 AC 0.5m2 0.6m", 0.0, flat(0.5, R0), 0.6),
        ("P2.2.11 gas r0.15 0.3m", 0.0, cyl(0.15, R0), 0.3),
        ("P2.2.15 kitchen 1.5m2 0.6m", 0.0, flat(1.5, R0), 0.6),
        ("P2.2.16 post r0.04 1.0m", 0.0, cyl(0.04, R0), 1.0),
        ("P2.2.17 toy r0.15 0.3m", 0.0, cyl(0.15, R0), 0.3),
        ("P2.2.18 cat_gnd r0.10 0.3m", -2.0, cyl(0.10, R0), 0.3),
        ("P2.2.18 cat_wall r0.10 1.82m", -2.0, cyl(0.10, 21.82) + 20.0*math.log10(21.82/23.64), 1.82),
        ("P2.3.15 porch r0.15 0.6m", -8.5, cyl(0.15, R0), 0.6),
    ]
    for name, Ro, shp, depth in objs:
        opn = R_OUT + Ro + shp; shd = opn - T_BND
        p_opn = 10**(R_OUT/10) * 10**(Ro/10) * 10**(shp/10)
        assert abs(10*math.log10(p_opn) - opn) < 1e-9
        print(f"  {name:28s}: depth={depth:.2f}m (<1.2? {str(depth<1.2):5s}) | open={opn:5.1f} (foc {opn+fg1:5.1f}) | shad={shd:5.1f} (foc {shd+fg1:5.1f}) dB")

def sec4_phase_3cm():
    print("=== [4] 3 cm ERROR COMPLEX VS STRENGTH (P2.8.1) ===")
    fr = np.linspace(1.6e9, 4.8e9, 401); dz = 0.03
    dphi = 4.0 * np.pi * fr * dz / C0
    err_rms_1 = np.sqrt(np.mean(np.abs(1.0 - np.exp(1j * dphi)) ** 2))
    k = 4.0 * np.pi * dz / C0
    mean_cos = (math.sin(k * 4.8e9) - math.sin(k * 1.6e9)) / (k * (4.8e9 - 1.6e9))
    err_rms_2 = math.sqrt(2.0 * (1.0 - mean_cos))
    dz_10_32 = 2.0 * math.asin(10**(-10/20) / 2.0) * C0 / (4.0 * math.pi * 3.2e9)
    dz_10_48 = 2.0 * math.asin(10**(-10/20) / 2.0) * C0 / (4.0 * math.pi * 4.8e9)
    print(f"  3cm complex sub residual: R1={20*math.log10(err_rms_1):+.2f} dB, R2={20*math.log10(err_rms_2):+.2f} dB (WORSE than 0 dB)")
    print(f"  Max dz for 10 dB complex cancel: {dz_10_32*1000:.2f} mm @3.2 GHz, {dz_10_48*1000:.2f} mm @4.8 GHz; range bin={C0/(2*3.2e9)*100:.2f} cm")

def sec5_wall_ceilings():
    print("=== [5] WALL CEILINGS FROM VILLA GEOMETRY (P2.9.1, P2.9.2, P2.9.3) ===")
    for vid in ("G501", "G502", "G503", "G504", "G505"):
        os.environ.update(HARD="1", VILLA=vid, SIDE="front")
        for m in ("villa", "villa_hard"):
            if m in sys.modules: del sys.modules[m]
        import villa as V
        G = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] < 0.1 and w["axis"] in "xy"]
        # Route 1: exact sum of wall segment lengths
        Lx = sum(w["b"] - w["a"] for w in G if w["axis"] == "x")
        Ly = sum(w["b"] - w["a"] for w in G if w["axis"] == "y")
        tot = Lx + Ly
        # Route 2: 0.1m grid count of unobstructed (0 inner walls in front) & total facing
        def count_layers(walls, rev=False):
            r = [0.0, 0.0, 0.0]
            for w in walls:
                for u in np.arange(w["a"] + 0.05, w["b"], 0.1):
                    n = sum(q["a"] < u < q["b"] and ((q["at"] > w["at"] + 0.05) if rev else (q["at"] < w["at"] - 0.05)) for q in walls)
                    r[min(n, 2)] += 0.1
            return np.array(r)
        rx = count_layers([w for w in G if w["axis"] == "x"])
        ry = max((count_layers([w for w in G if w["axis"] == "y"]), count_layers([w for w in G if w["axis"] == "y"], True)), key=lambda a: (a[0], a[1]))
        assert abs(rx.sum() - Lx) < 0.5 and abs(ry.sum() - Ly) < 0.5
        print(f"  {vid}: ground inner={tot:.1f}m | street-facing={Lx/tot*100:.0f}% ({Lx:.1f}m) | 1st-layer block street={rx[0]/tot*100:.0f}%, street+side={(rx[0]+ry[0])/tot*100:.0f}%")

def sec6_fast_scan_checks():
    print("=== [6] DIRECT VERIFICATION ON EXISTING AIMED 20 m SCANS (FAST) ===")
    import crane_far_v4 as V4, crane_far_v3 as V3, crane_far_c as C
    S = C.S

    # 6a: 5-house fast 316-pair _over + yard_gone + _back10(G501,G504)
    print("-- 6a: Garden copy & face echo on G501-G505 aimed _over / _back10 / yard_gone --")
    scans = [
        ("G501", "front", "raw_hollow_G501_front_far20_pole_back10.npz"),
        ("G501", "front", "raw_hollow_G501_front_far20_pole_back10_over.npz"),
        ("G501", "front", "raw_hollow_G501_front_far20_pole_back10_low_v_raven_yard_gone.npz"),
        ("G502", "front", "raw_hollow_G502_front_far20_pole_back10_over.npz"),
        ("G503", "front", "raw_hollow_G503_front_far20_pole_back10_over.npz"),
        ("G503", "front", "raw_hollow_G503_front_far20_pole_back10_low_v_raven_yard_gone.npz"),
        ("G504", "front", "raw_hollow_G504_front_far20_pole_back10.npz"),
        ("G504", "front", "raw_hollow_G504_front_far20_pole_back10_over.npz"),
        ("G505", "front", "raw_hollow_G505_front_far20_pole_back10_over.npz"),
    ]
    for h, side, fn in scans:
        p = f"/home/hex/Clew/results/neon/{fn}"
        os.environ.update(HARD="1", VILLA=h, SIDE=side)
        u, v, deep, flip, A0, A, z0, g = S.one(p, h, side)
        gap = float(np.load(p)["dist"]) - 20.0
        W = S.walls_of(h, side) + S.walls_of(h, side, True)
        L = [i for i, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - gap) <= .35 for w in W)]
        B = np.where(np.isfinite(A), A, -999.)[L]
        val = B[:, np.abs(v - gap) <= .12].max(1)
        ctl_d = 1.35 if abs(gap - 1.35) > 0.4 else gap + 0.7
        Lc = [i for i, x in enumerate(u) if not any(w["a"] < x < w["b"] and abs(w["at"] + .15 - ctl_d) <= .35 for w in W)]
        val_c = np.where(np.isfinite(A), A, -999.)[Lc][:, np.abs(v - ctl_d) <= .12].max(1)
        law = V3.heard(p)[3]
        P_all = C.places(dict(u=u, W=W))
        tot_m = sum(len(m) for m in P_all) * 0.1
        hid_m = sum(1 for m in P_all for z in m if abs(z - gap) <= 0.25 or abs(z - 2*gap) <= 0.25) * 0.1
        print(f"  {fn:66s} | face={law:+5.1f}dB | g={gap:.2f}m copy={np.median(val):5.1f}dB ({np.mean(val>-32):3.0%}>-32) ctl={np.median(val_c):5.1f}dB | hid={hid_m:.1f}/{tot_m:.1f}m")

    # 6b: Score yard_gone at hollow -32 dB & auto -44.6 dB
    print("-- 6b: yard_gone (G501, G503 front, 1.2/1.5m) scored at -32 dB & auto -44.6 dB --")
    for h in ("G501", "G503"):
        p = f"/home/hex/Clew/results/neon/raw_hollow_{h}_front_far20_pole_back10_low_v_raven_yard_gone.npz"
        q = V4.load(p)
        for lbl, lim in (("auto", q["lim"]), ("hollow_-32", -32.0)):
            M = V4.lines(q, "C", lim=lim)
            s_all, w_all, t_all, d_all = C.score(q, M)
            s_m1 = C.score(q, M, 1.0)[0]
            print(f"  {h} yard_gone ({lbl:10s} {lim:5.1f}dB): shown={s_all:.2f} of {t_all:.1f}m, wrong={w_all:.2f} of {d_all:.1f}m, moved1m={s_m1:.2f}")

    # 6c: P2.7.8 (OMP-20), P2.8.1 (+3cm shift), P2.8.20 (zero-phase |H|) on G502 west & front aimed (fast, <1s total!)
    print("-- 6c: P2.7.8 (OMP-20), P2.8.1 (+3cm shift), P2.8.20 (zero-phase |H|) on G502 aimed --")
    for side in ("west", "front"):
        p = f"/home/hex/Clew/results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"
        z = dict(np.load(p))
        H = z["H_hollow"].astype(np.complex64); tx = z["tx"].astype(float); rx = z["rx"].astype(float); fr = z["freqs"].astype(float)
        R0 = float(z["dist"]); gap = R0 - 20.0
        u_vals = np.unique(np.round(tx[:, 0], 3))
        L_walk = u_vals.max() - u_vals.min()
        dx_res = LAM * (R0 + gap) / (2.0 * L_walk)
        n_cells = L_walk / dx_res
        db_th = -10.0 * math.log10(max(1e-9, 1.0 - min(1.0, 20.0 / n_cells)))

        close = (np.abs(rx[:, 0] - tx[:, 0]) < 0.15) & (np.abs(rx[:, 2] - tx[:, 2]) < 0.05)
        Hc = H[close]; txc = tx[close]; rxc = rx[close]
        L_face = np.sqrt((rxc[:, 0] - txc[:, 0])**2 + (rxc[:, 2] - txc[:, 2])**2 + (2.0 * R0)**2)
        L_tgt = L_face + 2.0 * gap
        y_vec = np.mean(Hc * np.exp(1j * 2.0 * np.pi * L_tgt[:, None] * fr[None, :] / C0), axis=1)
        x_grid = np.linspace(u_vals.min() - 1.0, u_vals.max() + 1.0, 240)
        R_pt = np.sqrt((txc[:, 0:1] - x_grid[None, :])**2 + (txc[:, 2:3] - 2.55)**2 + (R0 + gap)**2)
        dL = 2.0 * R_pt - L_tgt[:, None]
        D_mat = np.sinc((fr[-1] - fr[0]) * dL / C0) * np.exp(-1j * 2.0 * np.pi * F_MID * dL / C0)
        D_norm = D_mat / (np.linalg.norm(D_mat, axis=0, keepdims=True) + 1e-12)
        res = y_vec.copy(); chosen = []
        for _ in range(20):
            idx = int(np.argmax(np.abs(D_norm.conj().T @ res)))
            if idx not in chosen: chosen.append(idx)
            coef, *_ = np.linalg.lstsq(D_mat[:, chosen], y_vec, rcond=None)
            res = y_vec - D_mat[:, chosen] @ coef
        db_omp = 10.0 * math.log10(float(np.sum(np.abs(y_vec)**2)) / max(float(np.sum(np.abs(res)**2)), 1e-30))
        med_drop = 20.0 * math.log10((np.median(np.abs(y_vec)) + 1e-30) / (np.median(np.abs(res)) + 1e-30))

        # +3cm shift complex vs strength
        y_shft = np.mean(Hc * np.exp(1j * 2.0 * np.pi * (L_tgt[:, None] + 2.0 * 0.03) * fr[None, :] / C0), axis=1)
        res_c = 10.0 * math.log10(np.mean(np.abs(y_vec - y_shft)**2) / np.mean(np.abs(y_vec)**2))
        res_m = 10.0 * math.log10(np.mean((np.abs(y_vec) - np.abs(y_shft))**2) / np.mean(np.abs(y_vec)**2))

        # Zero-phase |H| face gate
        tmp_mag = f"/tmp/neon_p2_mag_{side}.npz"
        np.savez(tmp_mag, **dict(z, H_hollow=np.abs(H).astype(np.complex64)))
        lr = V3.heard(p); lm = V3.heard(tmp_mag)
        os.remove(tmp_mag)

        print(f"  G502 {side:5s} | P2.7.8 N_cells={n_cells:.0f}, th={db_th:.2f}dB, OMP20={db_omp:.2f}dB (med {med_drop:.2f}dB) | P2.8.1 +3cm cplx={res_c:+.1f}dB mag={res_m:+.1f}dB | P2.8.20 face cplx={lr[3]:+.1f}dB(ok={lr[0]}) |H|={lm[3]:+.1f}dB(ok={lm[0]})")

    print(f"DONE in {time.time() - t0:.2f}s")

if __name__ == "__main__":
    sec1_marchenko()
    sec2_geometry_and_heights()
    sec3_garden_objects()
    sec4_phase_3cm()
    sec5_wall_ceilings()
    sec6_fast_scan_checks()
