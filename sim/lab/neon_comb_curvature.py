"""Task 2.2: Non-Uniform / Golomb Frequency Comb vs 8 MHz Aliasing & Range-Migration Curvature.
Reads raw H(pair, 401) from data/oneside/colab_home/raw502.tgz IN MEMORY via Python tarfile (zero disk extraction!).
Tests:
  1. Exact folded-echo energy at G502 back 6.48 m (across-street garden wall at 25.21 m, wrap period 18.74 m).
  2. Grid-periodicity check: prove numerically whether 200-tone non-uniform subsets of the 8 MHz grid eliminate the 18.74 m wrap (spoiler: they cannot!).
  3. True off-grid Golomb / jittered frequency comb vs uniform 8 MHz vs uniform 4 MHz on a planted 25.21 m echo + realistic interior walls.
  4. Range-migration wavefront curvature (d^2R/dx^2) directly on G502 back raw complex H(tx, rx, f):
     - Theoretical synthetic test: point scatterer at 6.48 m (R=9.77 m) vs 25.21 m (R=28.50 m) vs flat mirror wall.
     - Real G502 back test: measure phase curvature / matched focusing gain (1/R scan) at:
       * G502 back x=0.0, d=6.48 m (the confirmed folded across-street echo!)
       * True G502 back interior wall pixels
       * Random empty pixels
     - Controls: flat synthetic wall (curvature 0), random noise control.
Simulated data only. Never touches G401-G440.
Usage: OMP_NUM_THREADS=1 PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/neon_comb_curvature.py
"""
import io, os, sys, json, tarfile
os.environ["HARD"] = "1"
os.environ["VILLA"] = "G502"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
import villa as V

C0 = 299792458.0
TAR_PATH = "data/oneside/colab_home/raw502.tgz"
MEMBER = "walk_A_bnd_h_back_vG502.npz"
OUT_JSON = "results/neon/comb_curvature_results.json"


def load_raw_in_memory(tar_path, member_name):
    with tarfile.open(tar_path, "r:gz") as tf:
        m = tf.getmember(member_name)
        bio = io.BytesIO(tf.extractfile(m).read())
    z = np.load(bio)
    return {k: z[k] for k in ["H", "tx", "rx", "freqs"]}


def range_profile_direct(H, freqs, d_grid, a_dist, window=True):
    """Exact DFT evaluation (works for ANY uniform or non-uniform freqs!) at 2*(a+d)/c."""
    w = np.hanning(len(freqs)) if window else np.ones(len(freqs))
    w = w / (w.sum() + 1e-30)
    k = 2.0 * np.pi * freqs / C0
    tau2 = 2.0 * (a_dist + d_grid)  # round-trip path length (m)
    E = np.exp(1j * np.outer(tau2, k))  # (Nd, Nf)
    return (H * w[None, :]) @ E.T


def main():
    print(f"Reading {MEMBER} from {TAR_PATH} into memory (zero disk extraction)...")
    data = load_raw_in_memory(TAR_PATH, MEMBER)
    H = data["H"].astype(np.complex128)        # (Npairs, 401)
    tx = data["tx"].astype(np.float64)         # (Npairs, 3)
    rx = data["rx"].astype(np.float64)         # (Npairs, 3)
    freqs = data["freqs"].astype(np.float64)   # (401,)
    df = float(freqs[1] - freqs[0])
    R_amb = C0 / (2.0 * df)
    a = V.DISTS["back"]
    Dp = V.OUT["depth"]
    print(f"Loaded H shape={H.shape}, freqs={freqs[0]/1e9:.3f}..{freqs[-1]/1e9:.3f} GHz, df={df/1e6:.2f} MHz, R_amb={R_amb:.3f} m, a={a:.3f} m, Dp={Dp:.3f} m")

    # Separate main row (z ~ 2.0-2.3 m) and high row (z ~ 2.9-3.2 m)
    zm = 0.5 * (tx[:, 2] + rx[:, 2])
    m_main = zm < 2.5
    m_high = zm > 2.5
    # Quasi-monostatic pairs (|tx_x - rx_x| < 0.06 m) for clean range profile
    mid_x = 0.5 * (tx[:, 0] + rx[:, 0])
    sep_x = np.abs(tx[:, 0] - rx[:, 0])
    print(f"main pairs={m_main.sum()}, high pairs={m_high.sum()}, unique mid_x={len(np.unique(mid_x.round(2)))}, min/max sep_x={sep_x.min():.3f}/{sep_x.max():.3f}")

    # 1. Exact folded-echo energy at G502 back x ~ 0.0, d = 6.48 m
    # Also compare to plain outer wall echo (d=0.0 m) across the whole back side!
    d_fine = np.arange(-0.5, 19.0, 0.03)
    near_x0 = m_main & (mid_x >= -0.2) & (mid_x <= 0.6) & (sep_x < 0.35)
    near_plain = m_main & (mid_x >= 3.0) & (mid_x <= 10.0) & (sep_x < 0.15)
    rp_x0 = np.mean(np.abs(range_profile_direct(H[near_x0], freqs, d_fine, a)) ** 2, axis=0)
    rp_plain = np.mean(np.abs(range_profile_direct(H[near_plain], freqs, np.array([0.0]), a)) ** 2, axis=0)[0]
    rp_x0_db = 10 * np.log10(rp_x0 / (rp_plain + 1e-30) + 1e-30)

    # Peak around 6.48 m
    m648 = (d_fine >= 6.2) & (d_fine <= 6.75)
    d_pk648 = float(d_fine[m648][np.argmax(rp_x0_db[m648])])
    e_pk648 = float(rp_x0_db[m648].max())
    # Local noise floor around 5.5-6.1 and 6.9-7.5 m
    m_bg = ((d_fine >= 5.5) & (d_fine <= 6.1)) | ((d_fine >= 6.9) & (d_fine <= 7.5))
    bg_med = float(np.median(rp_x0_db[m_bg]))
    snr_648 = e_pk648 - bg_med
    # Compare energy across x near d=6.48 m to see if it's localized at x~0 or spans the whole back side!
    xs_u = np.unique(np.round(mid_x[m_main], 1))
    e_vs_x = []
    for xv in xs_u:
        mx = m_main & (np.abs(mid_x - xv) < 0.15) & (sep_x < 0.25)
        if not mx.any():
            continue
        p_out = np.mean(np.abs(range_profile_direct(H[mx], freqs, np.array([d_pk648]), a)) ** 2)
        e_vs_x.append((float(xv), float(10 * np.log10(p_out / (rp_plain + 1e-30) + 1e-30))))
    e_vs_x = np.array(e_vs_x)
    print(f"\n[1] G502 back x~0 folded-echo peak: d={d_pk648:.2f} m, level={e_pk648:.1f} dB rel plain outer wall, local bg={bg_med:.1f} dB, SNR={snr_648:.1f} dB")
    # Print top 5 x locations at d=6.48 m
    top_idx = np.argsort(-e_vs_x[:, 1])[:5]
    print("    Top 5 x positions at d=6.48 m:", [(round(float(e_vs_x[i, 0]), 2), round(float(e_vs_x[i, 1]), 1)) for i in top_idx])
    print("    Median across all x at d=6.48 m:", round(float(np.median(e_vs_x[:, 1])), 1), "dB")

    # 2. Prove grid-periodicity theorem on 200-tone subset of G502 8 MHz grid vs exact off-grid combs
    rng = np.random.default_rng(7)
    idx_sub200 = np.sort(rng.choice(len(freqs), size=200, replace=False))
    freqs_sub200 = freqs[idx_sub200]
    # Check ratio of peak at d_pk648 vs local bg on real data!
    rp_sub200 = np.mean(np.abs(range_profile_direct(H[near_x0][:, idx_sub200], freqs_sub200, d_fine, a)) ** 2, axis=0)
    rp_sub200_db = 10 * np.log10(rp_sub200 / (rp_plain + 1e-30) + 1e-30)
    snr_sub200 = float(rp_sub200_db[m648].max() - np.median(rp_sub200_db[m_bg]))
    # Compare at d_pk648 + R_amb (25.22 m!) using both full 401 and sub200 on REAL data: MUST BE IDENTICAL!
    d_pair_check = np.array([d_pk648, d_pk648 + R_amb])
    p_full_pair = np.mean(np.abs(range_profile_direct(H[near_x0], freqs, d_pair_check, a)) ** 2, axis=0)
    p_sub_pair = np.mean(np.abs(range_profile_direct(H[near_x0][:, idx_sub200], freqs_sub200, d_pair_check, a)) ** 2, axis=0)
    diff_full_db = float(10 * np.log10((p_full_pair[1] + 1e-30) / (p_full_pair[0] + 1e-30)))
    diff_sub_db = float(10 * np.log10((p_sub_pair[1] + 1e-30) / (p_sub_pair[0] + 1e-30)))
    print(f"\n[2] Grid-periodicity theorem check (d={d_pk648:.2f} m vs d+R_amb={d_pk648+R_amb:.2f} m):")
    print(f"    Full 401 uniform 8 MHz diff = {diff_full_db:+.6f} dB (EXACT alias)")
    print(f"    200-tone subset of 8 MHz grid diff = {diff_sub_db:+.6f} dB (STILL EXACT alias!), SNR@6.48={snr_sub200:.1f} dB")

    # 3. Synthetic planted-source comparison: 25.21 m echo + 2 interior walls at 3.0 m & 6.48 m (10 dB weaker than 25.21 m)
    # Test: (a) uniform 8 MHz (401 tones), (b) uniform 4 MHz (801 tones), (c) off-grid random-jittered 401 tones (1.6-4.8 GHz), (d) off-grid Golomb-like coprime 200 tones (1.6-4.8 GHz)
    f_u8 = np.linspace(1.6e9, 4.8e9, 401)
    f_u4 = np.linspace(1.6e9, 4.8e9, 801)
    # Off-grid jittered 401 tones
    f_jit401 = np.sort(np.clip(f_u8 + rng.uniform(-3.5e6, 3.5e6, size=len(f_u8)), 1.6e9, 4.8e9))
    # Off-grid 200 tones (irrational-ratio / low-discrepancy jittered spacing over 1.6-4.8 GHz)
    f_irr200 = np.sort(1.6e9 + 3.2e9 * np.sort(rng.random(200)))
    # Coprime two-grid 401 tones (201 at df1=16 MHz + 200 at df2=16.08 MHz -> beat period ~40 km!)
    f_cop401 = np.unique(np.concatenate([np.linspace(1.6e9, 4.8e9, 201), np.linspace(1.6e9, 4.8e9, 200)]))

    # Planted scene: ONLY the 25.21 m exterior echo (amp=1.0), measure leakage at apparent aliased depth 6.47 m
    # AND peak sidelobe floor across interior 0.5..11.0 m!
    d_test_int = np.arange(0.5, 11.0, 0.03)
    d_true_ext = 25.21
    d_alias = d_true_ext - R_amb
    comb_results = {}
    print("\n[3] Synthetic single planted across-street echo at d=25.21 m (aliased to 6.47 m at 8 MHz):")
    for name, fq in [
        ("uniform_8MHz_401", f_u8),
        ("subset_8MHz_200", freqs_sub200),
        ("uniform_4MHz_801", f_u4),
        ("offgrid_jitter_401", f_jit401),
        ("offgrid_rand_200", f_irr200),
        ("coprime_2grid_401", f_cop401),
    ]:
        h_syn = np.exp(-1j * 2 * np.pi * fq / C0 * 2.0 * (a + d_true_ext))[None, :]
        p_int = np.abs(range_profile_direct(h_syn, fq, d_test_int, a, window=True)[0]) ** 2
        p_tru = np.abs(range_profile_direct(h_syn, fq, np.array([d_true_ext]), a, window=True)[0, 0]) ** 2
        p_int_db = 10 * np.log10(p_int / (p_tru + 1e-30) + 1e-30)
        at_alias = float(p_int_db[np.argmin(np.abs(d_test_int - d_alias))])
        max_int = float(p_int_db.max())
        med_int = float(np.median(p_int_db))
        comb_results[name] = {
            "n_tones": len(fq),
            "leak_at_6.47_dB": round(at_alias, 2),
            "max_interior_dB": round(max_int, 2),
            "med_interior_dB": round(med_int, 2),
        }
        print(f"    {name:20s} (N={len(fq):3d}): leak@6.47={at_alias:6.2f} dB, max_int={max_int:6.2f} dB, med_int={med_int:6.2f} dB")

    # 4. Range-migration wavefront curvature (d^2R/dx^2 = 1/R) test!
    # For a target at apparent range R_app = a + d_app and center x0:
    # A point scatterer at true range R_true has two-way path R_tx + R_rx = sqrt((tx-x0)^2 + R_true^2) + sqrt((rx-x0)^2 + R_true^2)
    # Matching with curvature parameter R_curv (R_true = R_app vs R_app + R_amb vs inf [flat wall]):
    # Delay residual relative to broadside 2*R_app is: [sqrt((tx-x0)^2 + Rc^2) - Rc] + [sqrt((rx-x0)^2 + Rc^2) - Rc]
    def curvature_curve(H_sub, tx_x, rx_x, freqs_arr, x0, d_app, R_grid, a_dist):
        """Coherent aperture focusing power as a function of hypothesized curvature radius R_c (inf for flat wall)."""
        k = 2.0 * np.pi * freqs_arr / C0
        w = np.hanning(len(freqs_arr))
        w = w / w.sum()
        R_app = a_dist + d_app
        dx_t = tx_x - x0
        dx_r = rx_x - x0
        # Subsample every 2nd tone for speed? No, 401 is tiny and exact!
        out_p = []
        for Rc in R_grid:
            if np.isinf(Rc):
                delay_m = np.full(len(tx_x), 2.0 * R_app)
            else:
                delay_m = 2.0 * R_app + (np.sqrt(dx_t ** 2 + Rc ** 2) - Rc) + (np.sqrt(dx_r ** 2 + Rc ** 2) - Rc)
            # Coherent sum over pairs and frequencies
            ph = np.exp(1j * np.outer(delay_m, k))  # (Np, Nf)
            val = np.sum(H_sub * w[None, :] * ph)
            out_p.append(float(np.abs(val) ** 2))
        arr = np.array(out_p)
        return 10.0 * np.log10(arr / (arr.max() + 1e-30) + 1e-30)

    # First: synthetic point vs flat wall controls across G502 back actual geometry (aperture +-2.0 m)
    ap_x = np.linspace(-2.0, 2.0, 41)
    R_grid = np.array([5.0, 7.0, 9.77, 13.0, 18.0, 28.50, 50.0, np.inf])
    R_labels = [f"{r:.2f}" if np.isfinite(r) else "inf" for r in R_grid]
    R_app_648 = a + d_pk648  # ~9.77 m
    R_true_25 = a + 25.21    # ~28.50 m
    print(f"\n[4a] Synthetic curvature controls (4 m aperture, d_app={d_pk648:.2f} m, R_app={R_app_648:.2f} m vs R_true={R_true_25:.2f} m):")
    syn_curv = {}
    for label, Rc_true in [("point_R=9.77m", R_app_648), ("point_R=28.50m", R_true_25), ("flat_wall_inf", np.inf)]:
        if np.isinf(Rc_true):
            dm = np.full(len(ap_x), 2.0 * R_app_648)
        else:
            dm = 2.0 * R_app_648 + 2.0 * (np.sqrt(ap_x ** 2 + Rc_true ** 2) - Rc_true)
        hs = np.exp(-1j * np.outer(dm, 2.0 * np.pi * freqs / C0))
        cv = curvature_curve(hs, ap_x, ap_x, freqs, 0.0, d_pk648, R_grid, a)
        syn_curv[label] = {rl: round(float(c), 2) for rl, c in zip(R_labels, cv)}
        print(f"    {label:16s}: " + "  ".join(f"{rl}:{c:5.1f}" for rl, c in zip(R_labels, cv)))

    # Now measure on REAL G502 back data!
    # Check (i) the folded echo spot x=0.0..0.6, d=6.48 m (note x=0 is at the edge, so aperture is one-sided 0..3 m!)
    # Check (ii) actual interior wall pixels on G502 back (find back's ground-floor x-axis inner walls)
    in_x_walls = [w for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == "x"]
    dO = 0.2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1)
    real_curv = {}
    print(f"\n[4b] REAL G502 back curvature profiles (aperture <= 2.5 m around x0, main row):")
    # Folded spot x=0.0, d=6.48 m
    def eval_spot_curv(label, x0, d0, ap_half=2.5):
        ms = m_main & (np.abs(mid_x - x0) <= ap_half) & (sep_x < 0.35)
        if ms.sum() < 5:
            return None
        # Find exact peak within +-0.08 m using R=inf first to lock phase/range bin
        d_loc = np.arange(d0 - 0.10, d0 + 0.101, 0.01)
        p_loc = np.mean(np.abs(range_profile_direct(H[ms], freqs, d_loc, a)) ** 2, axis=0)
        d_best = float(d_loc[np.argmax(p_loc)])
        # Build R_grid relative to R_app = a + d_best, plus 28.5 and inf
        R_app_l = a + d_best
        Rg = np.array([max(2.0, R_app_l * 0.5), R_app_l, R_app_l + R_amb, 50.0, np.inf])
        cv = curvature_curve(H[ms], tx[ms, 0], rx[ms, 0], freqs, x0, d_best, Rg, a)
        gain_alias_minus_real = float(cv[2] - cv[1])  # >0 favors aliased far range!
        gain_inf_minus_real = float(cv[4] - cv[1])    # >0 favors flat mirror wall!
        rec = {
            "x0": round(float(x0), 2), "d_best": round(d_best, 3), "n_pairs": int(ms.sum()),
            "R_app": round(R_app_l, 2), "R_alias": round(R_app_l + R_amb, 2),
            "rel_db": {("0.5R" if i==0 else "R_app" if i==1 else "R_alias" if i==2 else "50m" if i==3 else "inf"): round(float(cv[i]), 2) for i in range(5)},
            "alias_minus_app_dB": round(gain_alias_minus_real, 2),
            "inf_minus_app_dB": round(gain_inf_minus_real, 2),
        }
        print(f"    {label:28s} (np={ms.sum():3d}, d={d_best:.3f}): 0.5R:{cv[0]:5.1f}  R_app:{cv[1]:5.1f}  R_alias:{cv[2]:5.1f}  50m:{cv[3]:5.1f}  inf:{cv[4]:5.1f} | alias-app={gain_alias_minus_real:+5.2f} dB, inf-app={gain_inf_minus_real:+5.2f} dB")
        return rec

    real_curv["folded_x0_d6.48"] = eval_spot_curv("folded_spot x=0.0 d=6.48", 0.0, d_pk648, ap_half=2.5)
    # Also test tighter aperture (1.5 m) and wider aperture (4.0 m) on the folded spot!
    real_curv["folded_x0_ap1.5"] = eval_spot_curv("folded_spot x=0.0 ap=1.5", 0.0, d_pk648, ap_half=1.5)
    real_curv["folded_x0_ap4.0"] = eval_spot_curv("folded_spot x=0.0 ap=4.0", 0.0, d_pk648, ap_half=4.0)

    # True interior walls on back side
    wall_recs = []
    for w in in_x_walls:
        d_w = (Dp - w["at"]) + dO
        xm = 0.5 * (w["a"] + w["b"])
        r_w = eval_spot_curv(f"true_{w['name']}", xm, d_w, ap_half=2.5)
        if r_w:
            wall_recs.append(r_w)
    real_curv["true_walls"] = wall_recs

    # Empty background sample (no wall within 0.5 m)
    # Pick x=6.0, d=4.8 m and x=8.0, d=7.8 m if clear
    bg_recs = []
    for bx, bd in [(4.0, 5.2), (8.0, 6.2), (10.0, 7.5)]:
        if all(abs((Dp - w["at"]) + dO - bd) > 0.5 for w in in_x_walls):
            r_b = eval_spot_curv(f"empty_x{bx}_d{bd}", bx, bd, ap_half=2.5)
            if r_b:
                bg_recs.append(r_b)
    real_curv["empty_bg"] = bg_recs

    # Check spectral amplitude tilt (1.6-2.4 GHz vs 4.0-4.8 GHz) at folded spot vs true walls (bonus blind idea check!)
    print("\n[5] Bonus quick check — Spectral tilt (high band 4.0-4.8 GHz minus low band 1.6-2.4 GHz) at folded spot vs true walls:")
    f_lo = freqs <= 2.4e9
    f_hi = freqs >= 4.0e9
    def spec_tilt(x0, d0):
        ms = m_main & (np.abs(mid_x - x0) <= 0.4) & (sep_x < 0.25)
        if not ms.any():
            return None
        plo = np.mean(np.abs(range_profile_direct(H[ms][:, f_lo], freqs[f_lo], np.array([d0]), a)) ** 2)
        phi = np.mean(np.abs(range_profile_direct(H[ms][:, f_hi], freqs[f_hi], np.array([d0]), a)) ** 2)
        return float(10 * np.log10((phi + 1e-30) / (plo + 1e-30)))
    tilt_fold = spec_tilt(0.0, d_pk648)
    tilt_outer = spec_tilt(5.0, 0.0)
    tilt_walls = [spec_tilt(0.5 * (w["a"] + w["b"]), (Dp - w["at"]) + dO) for w in in_x_walls]
    print(f"    outer wall (0 crossings): {tilt_outer:+.2f} dB" if tilt_outer is not None else "    outer: n/a")
    print(f"    folded spot x=0 d=6.48:   {tilt_fold:+.2f} dB" if tilt_fold is not None else "    folded: n/a")
    print(f"    true inner walls:         {[round(t, 2) for t in tilt_walls if t is not None]} dB")

    res = {
        "folded_peak": {"d_m": d_pk648, "level_vs_outer_dB": e_pk648, "bg_med_dB": bg_med, "snr_dB": snr_648},
        "grid_periodicity": {"full_401_diff_dB": diff_full_db, "sub_200_diff_dB": diff_sub_db, "sub_200_snr_dB": snr_sub200},
        "comb_synthetic": comb_results,
        "curvature_synthetic": syn_curv,
        "curvature_real": real_curv,
        "spectral_tilt_dB": {"outer": tilt_outer, "folded_6.48": tilt_fold, "true_walls": tilt_walls},
    }
    os.makedirs("results/neon", exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=2)
    print(f"\nSaved {OUT_JSON}")


if __name__ == "__main__":
    main()
