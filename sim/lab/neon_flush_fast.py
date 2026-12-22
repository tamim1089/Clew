"""Neon Fast Flush-Wall Experiment (Colab GPU) using EXACT K.run_split (all 12 repairs intact!).
Runs the 4-way Route 1 Kill Test on G502 EAST (old standoff got 4% heard!):
  (A) flush05_fb40: DIST=0.05 m, FB_DB=40 dB (flush against outer wall + absorber back-box)
  (B) flush05_fb20: DIST=0.05 m, FB_DB=20 dB (flush against wall, standard 20 dB back-lobe)
  (C) stand_fb40:   DIST=1.83 m, FB_DB=40 dB (old standoff distance, 40 dB back-shield)
  (D) stand_fb20:   DIST=1.83 m, FB_DB=20 dB (old baseline reproduced at same rays)
Also supports tracing full 4 sides of any villa (`villa_flush <VILLA> <dist> <fb>`).

Everything is SIMULATED (Sionna RT 2.2.1 with all 12 repairs active, HOLLOW=1).
"""
import os, sys, time, json, gc
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

def trace_side_exact(villa, side, dist_m, fb_db, rays=2000000, rows_list=((2.0, 2.3),), tag_extra=""):
    os.environ.update(
        VILLA=villa, HARD="1", SIDE=side, DIST_M=str(dist_m), FB_DB=str(fb_db),
        ELEMENT="tr38901", DIFFRACTION="1", HOLLOW="1", EDGE_MIX="2", S_FIX="1",
        JOINTS="1", RIM_PAIRS="1", EDGE_TONES="1", HOLLOW_RIMS="1", SHORT_BOUNCES="1",
        RAY_PASS="0.8", RAYS=str(rays), SPEC_TABLE="134217728", MAX_PATHS="8388608",
        TX_PER_TRACE="1",
    )
    import importlib
    import villa as V; importlib.reload(V)
    import walk_hollow as K; importlib.reload(K)
    import around_hollow as A; importlib.reload(A)

    V.DIST = float(dist_m)
    K.FB_DB = float(fb_db)
    K.YAW_DEG = A.YAW[side]
    # Re-register antenna pattern cleanly if FB_DB changed across runs in same process
    if K.FB_DB != 30:
        import drjit as dr, mitsuba as mi
        from sionna.rt import register_antenna_pattern
        from sionna.rt.antenna_pattern import PolarizedAntennaPattern
        fb_val = float(fb_db)
        pat_name = f"clew_fb{int(round(fb_val))}"
        def v_pat(theta, phi, fb=fb_val):
            phi = phi + dr.pi; phi -= dr.floor(phi / (2 * dr.pi)) * 2 * dr.pi; phi -= dr.pi; b = 65 / 180 * dr.pi
            cut = dr.minimum(12 * ((theta - dr.pi / 2) / b) ** 2, fb) + dr.minimum(12 * (phi / b) ** 2, fb)
            return mi.Complex2f(dr.sqrt(dr.power(10.0, (8.0 - dr.minimum(cut, fb)) / 10)), 0)
        try:
            register_antenna_pattern(pat_name, lambda *, polarization, polarization_model="tr38901_2":
                                     PolarizedAntennaPattern(v_pattern=v_pat, polarization=polarization, polarization_model=polarization_model))
        except Exception:
            pass
        K.element = lambda pn=pat_name: pn

    os.environ["VILLA"] = f"{villa}_nf_{side}_{tag_extra}"
    xml, objs = K.build("A_bnd")
    os.environ["VILLA"] = villa

    DEPTH = next(w["at"] for w in V.WALLS if w["name"] == "back")
    W_HOUSE = 15.0
    end = (W_HOUSE if side in ("back", "front") else DEPTH) + 1.5

    H_list, HH_list, T_list, R_list = [], [], [], []
    t0 = time.time()
    WIN = 0.4
    n_win = 0
    for rows in rows_list:
        tx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-1.5, end, K.TX_DX)]
        rx = [(x, -float(dist_m), z) for z in rows for x in np.arange(-1.5 + K.RX_DX / 2, end, K.RX_DX)]
        if V.OUT:
            lo, hi = [V.GAPS[q] - .25 for q in (("west", "east") if side in ("back", "front") else ("front", "back"))]
            tx = [p for p in tx if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9]
            rx = [p for p in rx if -lo - 1e-9 <= p[0] <= end - 1.5 + hi + 1e-9]
        for a_x in np.arange(-1.5, end, WIN):
            t = [p for p in tx if a_x - 1e-9 <= p[0] < a_x + WIN - 1e-9]
            r = [p for p in rx if any(abs(p[0] - q[0]) <= K.PANEL_W + 1e-9 for q in t)]
            if not t: continue
            th, rh = A.to_house(side, t), A.to_house(side, r)
            h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))
            for i, q in enumerate(r):
                for j, p in enumerate(t):
                    if abs(q[0] - p[0]) <= K.PANEL_W:
                        H_list.append(h_[i, j]); T_list.append(p); R_list.append(q)
                        if K.H_HOLLOW is not None:
                            HH_list.append(K.H_HOLLOW[i, j])
            n_win += 1
            if n_win % 10 == 0:
                print(f"  [{villa} {side} {tag_extra}] {n_win} windows done in {time.time()-t0:.1f}s", flush=True)

    dt = time.time() - t0
    out_dir = "/content/neon_out"
    os.makedirs(out_dir, exist_ok=True)
    H_arr = (np.array(HH_list) * K.ELEMENT_SCALE).astype(np.complex64)
    T_arr = np.array(T_list, np.float32); R_arr = np.array(R_list, np.float32)

    from scan_small import profile, EDGES
    L_side, dp_side = (15.0, DEPTH) if side in ("back", "front") else (DEPTH, 15.0)
    x_p, d_p, Z_p, S_p = profile(H_arr.reshape(len(T_arr), -1, H_arr.shape[-1])[:, 0],
                                 T_arr, R_arr, K.FREQS, float(dist_m), L_side, dp_side)
    out_prof = f"{out_dir}/prof_hollow_{villa}_{side}_{tag_extra}.npz"
    np.savez_compressed(out_prof, S=S_p, x=x_p, d=d_p, z=Z_p, f=EDGES / 1e9,
                        dist=float(dist_m), fb_db=float(fb_db), rays=int(rays), elapsed_s=dt)
    print(f"DONE {villa} {side} {tag_extra}: dist={dist_m} fb={fb_db} pairs={len(H_arr)} time={dt:.1f}s max_want={max(p[0] for p in K.PATH_COUNT):,}", flush=True)
    return out_prof

def quick_score_single_side(prof_path, villa, side):
    os.environ["VILLA"] = villa; os.environ["HARD"] = "1"; os.environ["SIDE"] = side
    import importlib
    import villa as V; importlib.reload(V)
    from garden_sub import tones, outer
    from up_subtract_test import match
    from scipy.ndimage import maximum_filter1d

    q = np.load(prof_path)
    Dp = V.OUT["depth"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1)
    place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)
    near = lambda x, U, m: np.any([(x > u[0] - m) & (x < u[1] + m) for u in U] + [np.zeros(len(x), bool)], 0)
    z, x, d, f, a = q["z"].astype(float), q["x"], q["d"], q["f"] * 1e9, float(q["dist"])
    L = 15. if side in ("back", "front") else Dp
    lo = z.max(1) < 2.5 if (z.max(1) < 2.5).any() else np.ones(len(z), bool)
    S = q["S"][lo].astype(complex); F = tones(f)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    wi = [u for u in o["windows"] if u[2] - .2 < z[lo].max() and u[3] + .2 > z[lo].min()]
    ins = (x > .6) & (x < L - .6)
    plain = ins & ~near(x, wi, .5) & ~near(x, o["doors"], .5)
    tell = ins & ~near(x, o["doors"], .3)
    T0 = outer(S, d, F)[:, plain]
    T0 = (np.median(T0.real, 1) + 1j * np.median(T0.imag, 1))[:, None] * np.hanning(len(F) + 2)[1:-1][:, None]
    T0 = np.broadcast_to(T0, (len(S), len(x), *F.shape))
    DG = 0.03
    G = np.arange(.45, min(d[-1] - .5, (Dp if side in ("back", "front") else 15.) - .6), DG)
    M_raw = np.concatenate([match(S[:, :, k_], x, d[k_], F, T0, G[i:i + 25])
                            for i in range(0, len(G), 25)
                            for k_ in [np.abs(d - G[i:i + 25].mean()) < .9]], 1) + 20 * np.log10((a + G) / max(a, 0.25))[None]
    M_raw[~tell] = np.nan
    M = np.stack([np.nanmedian(M_raw[max(0, i - 7):i + 8], 0) if tell[max(0, i - 7):i + 8].any()
                  else np.full(len(G), np.nan) for i in range(len(x))])
    M[~tell] = np.nan

    ax = "x" if side in ("back", "front") else "y"
    FW = [(w, place[side](w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]
    has = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) for w, p in FW])
    P_arr = np.array([p for w, p in FW])
    order = np.array([(has & (P_arr[:, None] < p - .02)).sum(0) for p in P_arr])
    at = P_arr[:, None] + dO + dI * order

    A = np.nan_to_num(M, nan=-999.)
    h_w = int(0.25 / DG)
    pk = (A == maximum_filter1d(A, 2 * h_w + 1, axis=1)) & (A > -900)
    tot = has.sum() * 0.1
    nw_vals, w_vals = [], []
    for i in range(len(x)):
        if not tell[i]: continue
        for j in range(len(G)):
            if not np.isfinite(M[i, j]): continue
            dmin = np.where(has[:, i], np.abs(at[:, i] - G[j]), 9.).min() if len(has) else 9.
            if dmin > 0.5: nw_vals.append(M[i, j])
            elif dmin < 0.15: w_vals.append(M[i, j])
    clutter_med = float(np.median(nw_vals)) if nw_vals else np.nan
    clutter_p90 = float(np.percentile(nw_vals, 90)) if nw_vals else np.nan
    wall_med = float(np.median(w_vals)) if w_vals else np.nan

    best = {}
    for w_lim in (0.5, 0.2, 0.1, 0.05, 0.01):
        b_sh = 0.0; b_mv = 0.0
        for T in np.arange(-80, 20, 0.5):
            on = pk & (A > T); ii, jj = np.nonzero(on)
            if not len(ii): continue
            D_v = G[jj]
            tr = np.array([has[:, q] for q in ii]).reshape(-1, len(has))
            dist = np.where(tr, np.abs(at[:, ii].T - D_v[:, None]), 9.).min(1)
            hit = np.array([[(np.abs(D_v[ii == k] - at[n, k]) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
            sh = hit.sum() * 0.1; dr = len(ii) * 0.1; wr = (dist > 0.30).sum() * 0.1
            if dr >= 0.5 and wr <= w_lim * dr:
                if sh / tot > b_sh:
                    b_sh = sh / tot
                    hit_m = np.array([[(np.abs(D_v[ii == k] - (at[n, k] + 2.5)) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                    b_mv = hit_m.sum() * 0.1 / tot
        best[w_lim] = (round(b_sh, 3), round(b_mv, 3))

    print(f"\n[SCORE {os.path.basename(prof_path)}] wall_med={wall_med:.1f} dB, clutter_med={clutter_med:.1f}, clutter_p90={clutter_p90:.1f} | SINR_med={wall_med-clutter_med:+.1f} dB, SINR_p90={wall_med-clutter_p90:+.1f} dB", flush=True)
    print(f"  RAW (NO SHELL!) shown@(50%/20%/10%/5%/1% wrong): " + " | ".join(f"{int(k*100)}%:{v[0]:.3f}(mv:{v[1]:.3f})" for k, v in best.items()), flush=True)
    for n, (w, p) in enumerate(FW):
        idx = np.flatnonzero(has[n])
        vals = [np.nanmax(M[i, max(0, np.argmin(np.abs(G - at[n, i]))-4):np.argmin(np.abs(G - at[n, i]))+5]) for i in idx if tell[i]]
        vals = [u for u in vals if np.isfinite(u)]
        if vals:
            print(f"    wall {w['name']:12s} d={np.median(at[n,idx]):5.2f}m: peak={np.median(vals):5.1f} dB (over clutter_med {np.median(vals)-clutter_med:+5.1f} dB, over p90 {np.median(vals)-clutter_p90:+5.1f} dB)", flush=True)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "east_ablation":
        rays = int(os.environ.get("NEON_RAYS", "2000000"))
        for dist_m, fb_db, tag in [(0.05, 40.0, "flush05_fb40"), (0.05, 20.0, "flush05_fb20"), (1.83, 40.0, "stand_fb40"), (1.83, 20.0, "stand_fb20")]:
            p = trace_side_exact("G502", "east", dist_m, fb_db, rays=rays, rows_list=((2.0, 2.3),), tag_extra=tag)
            quick_score_single_side(p, "G502", "east")
    elif mode == "villa_flush":
        villa = sys.argv[2]; dist_m = float(sys.argv[3]); fb_db = float(sys.argv[4])
        rays = int(os.environ.get("NEON_RAYS", "2000000"))
        rows_list = ((2.0, 2.3), (2.9, 3.2)) if os.environ.get("TWO_ROWS", "0") == "1" else ((2.0, 2.3),)
        for s in ("west", "east", "back", "front"):
            p = trace_side_exact(villa, s, dist_m, fb_db, rays=rays, rows_list=rows_list, tag_extra=f"flush{int(dist_m*100):02d}_fb{int(fb_db)}")
            quick_score_single_side(p, villa, s)
