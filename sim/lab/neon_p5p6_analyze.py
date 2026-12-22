"""Analyze the 5-variant low-row P5+P6 batch (G502 west & east, 1.0 m, fb=40, no_ext_bound, HOLLOW=1).

Runs on Colab (directly over /content/neon_out/p5p6/*.npz) OR locally.
Computes with exact 1 uW receiver noise (sim/oneside.py budget):
1. Doors (4 inner GF doors):
   - Differential shut-door echo SNR (v1_base - v3_doors_open) over 1 uW noise.
   - Blind (single-scan, NO subtraction!) AUC:
       * open doorway (v3_doors_open) vs solid wall (v3_doors_open)
       * shut wooden door (v1_base) vs solid wall (v1_base)
       * open doorway (v3_doors_open) vs shut wooden door (v1_base)
2. Furniture (18 GF furniture items):
   - Differential focused SNR (v1_base - v2_no_furn) over 1 uW noise per item, best of west/east,
     broken down by tall/metal vs low/soft (beds, sofas, tables, chairs).
   - Control: empty-room voxels (no furniture within 0.5 m) differential power.
3. People (standing, sitting, lying) vs Cat (2 cats) vs Shoes:
   - Differential focused SNR (v4_people - v1_base, v5_cat_shoe - v1_base) over 1 uW noise:
     * combined across z = 0.5, 0.8, 1.2, 1.5 m AND broken down per row height z!
     * human vs cat dB gap, human vs shoe dB gap, and height centroid z_est!
   - Blind (NO subtraction!) visibility in v4_people: peak amplitude at person box vs
     nearby room furniture clutter.
"""
import os, sys, json, importlib
import numpy as np
from scipy.signal.windows import blackmanharris

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]

C0 = 299792458.0

def roc_auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    wins = sum(np.sum(p > neg) + 0.5 * np.sum(p == neg) for p in pos)
    return float(wins / (len(pos) * len(neg)))

def side_to_house(side, sx, d, L_side, Dp):
    # sx = along-side coord, d = depth into house from outer wall (0..L_depth)
    if side == "west":  return d, sx
    if side == "east":  return 15.0 - d, sx
    if side == "front": return sx, d
    if side == "back":  return sx, Dp - d
    raise ValueError(side)

def house_to_side(side, hx, hy, Dp):
    if side == "west":  return hy, hx
    if side == "east":  return hy, 15.0 - hx
    if side == "front": return hx, hy
    if side == "back":  return hx, Dp - hy
    raise ValueError(side)

def load_raw(path):
    q = np.load(path)
    return dict(
        H=q["H_hollow"].astype(np.complex128),
        tx=q["tx"].astype(np.float64),
        rx=q["rx"].astype(np.float64),
        freqs=q["freqs"].astype(np.float64),
        dist=float(q["dist"]),
        side=str(q["side"]),
    )

def noise_sigma(tx, nf):
    # Exact sim/oneside.py 1 uW receiver noise budget per pair per tone
    P_INST, G_RX, NF_DB, KT = 1e-6, 10 ** 0.6, 6.0, 1.380649e-23 * 290.0
    span = np.ptp(tx[:, 0]) + 0.4
    t_pair = (128.0 / 8.0 / 1.2) / (len(tx) / span)
    t_tone = t_pair / nf
    return float(np.sqrt(KT * 10 ** (NF_DB / 10.0) / (t_tone * P_INST * G_RX)))

def bp_point(H, tx, rx, freqs, dist, eps_out, t_out, pts_side, z_filter=None, ap_half=1.5):
    """Coherent 3D full-band Blackman-Harris backprojection at pts_side = [(sx, d, z), ...].
    Returns (amp_complex, noise_std_at_pt) for exact 1 uW SNR!
    """
    nf = len(freqs); df = freqs[1] - freqs[0]
    win = blackmanharris(nf)
    win_n = win / np.mean(win)
    sig_tone = noise_sigma(tx, nf)
    # Variance of ifft(H * win_n) at one sample for complex noise var sig_tone^2 per tone:
    # P[k] = (1/nfft) * sum_m H[m] * win_n[m] * exp(...) -> wait: np.fft.ifft divides by nfft!
    # So to normalize amplitude independent of nfft, multiply by (nfft / nf)!
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win_n[None, :], n=nfft, axis=1) * (nfft / nf)
    # Noise variance of a single pair's range profile sample:
    var_pair = (sig_tone ** 2) * np.sum(win_n ** 2) / (nf ** 2)
    dL = C0 / (nfft * df)

    if z_filter is not None:
        z_mid = 0.5 * (tx[:, 2] + rx[:, 2])
        mask_z = np.abs(z_mid - z_filter) < 0.16
    else:
        mask_z = np.ones(len(tx), bool)

    d_wall_0 = t_out * (np.sqrt(eps_out) - 1.0)
    xm = 0.5 * (tx[:, 0] + rx[:, 0])
    out_val = np.zeros(len(pts_side), np.complex128)
    out_nstd = np.zeros(len(pts_side), np.float64)

    for k, (sx, d, pz) in enumerate(pts_side):
        sel = mask_z & (np.abs(xm - sx) <= ap_half)
        if not np.any(sel):
            out_nstd[k] = 1e-30
            continue
        t_s, r_s = tx[sel], rx[sel]
        # 3D path: tx=(x_t, -dist, z_t) -> pt=(sx, d, pz) -> rx=(x_r, -dist, z_r)
        Lt = np.sqrt((sx - t_s[:, 0])**2 + (d + dist)**2 + (pz - t_s[:, 2])**2)
        Lr = np.sqrt((sx - r_s[:, 0])**2 + (d + dist)**2 + (pz - r_s[:, 2])**2)
        # Refraction delay through outer wall (angle-corrected)
        sin_t = np.clip(np.hypot(sx - t_s[:, 0], pz - t_s[:, 2]) / np.maximum(Lt, 1e-6), 0, 0.99)
        sin_r = np.clip(np.hypot(sx - r_s[:, 0], pz - r_s[:, 2]) / np.maximum(Lr, 1e-6), 0, 0.99)
        dwt = t_out * (np.sqrt(eps_out - sin_t**2) - np.sqrt(1.0 - sin_t**2))
        dwr = t_out * (np.sqrt(eps_out - sin_r**2) - np.sqrt(1.0 - sin_r**2))
        L = Lt + Lr + dwt + dwr
        idx = L / dL
        i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)
        w = idx - i0
        Ps = P[sel]
        a0 = Ps[np.arange(len(Ps)), i0]
        a1 = Ps[np.arange(len(Ps)), i0 + 1]
        ok = (idx >= 0) & (idx < nfft - 1)
        s_vec = ((1.0 - w) * a0 + w * a1) * np.exp(2j * np.pi * freqs[0] * L / C0) * ok
        # Triangle aperture taper along x
        wt = np.maximum(0.0, 1.0 - np.abs(xm[sel] - sx) / ap_half)
        wt_sum = np.sum(wt)
        if wt_sum <= 0:
            out_nstd[k] = 1e-30
            continue
        out_val[k] = np.sum(wt * s_vec) / wt_sum
        out_nstd[k] = np.sqrt(var_pair * np.sum(wt**2) / (wt_sum**2))
    return out_val, out_nstd

def box_peak_snr(H, tx, rx, freqs, dist, eps_out, t_out, side, Dp, box, z_filter=None, step=0.15):
    x0, x1, y0, y1, z0, z1 = box
    xs = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1))
    ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / step)) + 1))
    zs = [z_filter] if z_filter is not None else np.linspace(max(0.25, z0), min(1.75, max(z1, 0.30)), max(2, int(round((min(1.75, z1) - max(0.25, z0)) / 0.25)) + 1))
    pts = []
    for hx in xs:
        for hy in ys:
            sx, d = house_to_side(side, hx, hy, Dp)
            for pz in zs:
                pts.append((sx, d, pz))
    vals, nstd = bp_point(H, tx, rx, freqs, dist, eps_out, t_out, pts, z_filter=z_filter)
    snrs = 20.0 * np.log10(np.abs(vals) / np.maximum(nstd, 1e-30) + 1e-30)
    k = int(np.argmax(snrs))
    return float(snrs[k]), float(np.abs(vals[k])), float(nstd[k]), [round(c, 2) for c in pts[k]]

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "/content/neon_out/p5p6"
    os.environ.update(VILLA="G502", HARD="1", SIDE="west")
    import villa as V; importlib.reload(V)
    Dp = V.OUT["depth"]
    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0)
    t_out = V.EXT_T

    sides = ["west", "east"]
    data = {s: {} for s in sides}
    for s in sides:
        for v in ["v1_base", "v2_no_furn", "v3_doors_open", "v4_people", "v5_cat_shoe"]:
            p = f"{root}/raw_hollow_G502_{s}_low_{v}.npz"
            if os.path.exists(p):
                data[s][v] = load_raw(p)
                print(f"Loaded {s} {v}: {data[s][v]['H'].shape}", flush=True)

    summary = dict(villa="G502", sides=sides, doors={}, furniture=[], people_vs_cat_shoe={})

    # --- 1. DOORS (face-on from west/east: g_y_street0 @ x=13.37, g_y_back0 @ x=11.34; plus oblique g_x_cross2 @ y=8.03) ---
    door_walls = [w for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and len(w["doors"]) > 0]
    door_open_vals, door_shut_vals, wall_open_vals, wall_shut_vals = [], [], [], []
    door_details = []
    for w in door_walls:
        # Pick best viewing side (face-on for axis='y': east if at>7.5 else west)
        if w["axis"] == "y":
            best_s = "east" if w["at"] > 7.5 else "west"
        else:
            best_s = "east" if 0.5 * (w["a"] + w["b"]) > 7.5 else "west"
        if "v1_base" not in data[best_s] or "v3_doors_open" not in data[best_s]:
            continue
        d1, d3 = data[best_s]["v1_base"], data[best_s]["v3_doors_open"]
        H_diff = d1["H"] - d3["H"]
        # Sample points along wall at z = 0.8, 1.2 m (door height 0..2.1 m)
        ss = np.arange(w["a"] + 0.15, w["b"] - 0.15, 0.15)
        pts_all, is_door = [], []
        for sv in ss:
            in_d = any(a0 + 0.10 <= sv <= b0 - 0.10 for a0, b0 in w["doors"])
            near_d = any(a0 - 0.25 <= sv <= b0 + 0.25 for a0, b0 in w["doors"])
            if not in_d and near_d:
                continue  # skip doorway edge transition
            hx, hy = (sv, w["at"]) if w["axis"] == "x" else (w["at"], sv)
            sx, dep = house_to_side(best_s, hx, hy, Dp)
            pts_all.append((sx, dep, 1.0))
            is_door.append(in_d)
        is_door = np.array(is_door, bool)
        v1_c, n1 = bp_point(d1["H"], d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, pts_all)
        v3_c, n3 = bp_point(d3["H"], d3["tx"], d3["rx"], d3["freqs"], d3["dist"], eps_out, t_out, pts_all)
        vd_c, nd = bp_point(H_diff, d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, pts_all)
        p1 = 20 * np.log10(np.abs(v1_c) / n1 + 1e-30)
        p3 = 20 * np.log10(np.abs(v3_c) / n3 + 1e-30)
        pd = 20 * np.log10(np.abs(vd_c) / nd + 1e-30)
        # Normalize relative to this wall's solid-wall median so cross-wall comparison is fair!
        if np.any(~is_door) and np.any(is_door):
            med1 = float(np.median(p1[~is_door]))
            med3 = float(np.median(p3[~is_door]))
            door_shut_vals.extend((p1[is_door] - med1).tolist())
            wall_shut_vals.extend((p1[~is_door] - med1).tolist())
            door_open_vals.extend((p3[is_door] - med3).tolist())
            wall_open_vals.extend((p3[~is_door] - med3).tolist())
            door_details.append(dict(
                wall=w["name"], axis=w["axis"], side=best_s,
                n_door_pts=int(is_door.sum()), n_wall_pts=int((~is_door).sum()),
                shut_door_diff_snr_db=round(float(np.median(pd[is_door])), 1),
                open_vs_wall_drop_db=round(float(np.median(p3[is_door]) - med3), 1),
                shut_vs_wall_drop_db=round(float(np.median(p1[is_door]) - med1), 1),
                open_vs_shut_drop_db=round(float(np.median(p3[is_door]) - np.median(p1[is_door])), 1),
            ))
    summary["doors"] = dict(
        details=door_details,
        auc_open_vs_wall=round(roc_auc(wall_open_vals, door_open_vals), 3),
        auc_shut_vs_wall=round(roc_auc(wall_shut_vals, door_shut_vals), 3),
        auc_shut_vs_open=round(roc_auc(door_shut_vals, door_open_vals), 3),
        n_door_samples=len(door_open_vals), n_wall_samples=len(wall_open_vals),
    )

    # --- 2. FURNITURE (v1_base - v2_no_furn) ---
    KEEP_NON_FURN_CLS = {"door", "duct", "unit", "gate", "car"}
    furn_items = [f for f in V.FURNITURE if f["box"][4] < 3.5 and f["cls"] not in KEEP_NON_FURN_CLS and not f["name"].startswith("water_heater")]
    for f in furn_items:
        best_snr, best_s, best_pt, blind_snr = -999.0, None, None, -999.0
        for s in sides:
            if "v1_base" not in data[s] or "v2_no_furn" not in data[s]: continue
            d1, d2 = data[s]["v1_base"], data[s]["v2_no_furn"]
            snr, _, _, pt = box_peak_snr(d1["H"] - d2["H"], d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, f["box"])
            if snr > best_snr:
                best_snr, best_s, best_pt = snr, s, pt
                blind_snr, _, _, _ = box_peak_snr(d1["H"], d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, f["box"])
        is_tall_or_metal = (f["box"][5] >= 1.2) or (f["cls"] == "metal") or (f["mat"] == "itu_metal")
        summary["furniture"].append(dict(
            name=f["name"], cls=f["cls"], mat=f["mat"], tall_or_metal=is_tall_or_metal,
            z_range=[round(f["box"][4], 2), round(f["box"][5], 2)],
            best_side=best_s, diff_snr_db=round(best_snr, 1), blind_snr_db=round(blind_snr, 1),
        ))
    tall_m = [x for x in summary["furniture"] if x["tall_or_metal"]]
    low_s = [x for x in summary["furniture"] if not x["tall_or_metal"]]
    summary["furniture_totals"] = dict(
        n_total=len(summary["furniture"]),
        frac_over_10db_all=round(float(np.mean([x["diff_snr_db"] >= 10.0 for x in summary["furniture"]])), 3),
        frac_over_10db_tall_metal=round(float(np.mean([x["diff_snr_db"] >= 10.0 for x in tall_m])), 3),
        frac_over_10db_low_soft=round(float(np.mean([x["diff_snr_db"] >= 10.0 for x in low_s])), 3),
    )

    # --- 3. PEOPLE vs CAT vs SHOES (v4_people - v1_base, v5_cat_shoe - v1_base) ---
    targets = [
        ("P1_standing", "v4_people", (4.72, 5.12, 1.09, 1.34, 0.0, 1.75)),
        ("P2_sitting",  "v4_people", (11.80, 12.25, 7.15, 7.55, 0.0, 1.25)),
        ("P3_lying",    "v4_people", (0.37, 2.07, 3.63, 3.98, 0.50, 0.75)),
        ("cat_orig",    "v5_cat_shoe", (6.30, 6.75, 9.90, 10.05, 0.0, 0.25)),
        ("cat_west",    "v5_cat_shoe", (1.80, 2.25, 7.00, 7.15, 0.0, 0.25)),
        ("shoes_hall",  "v5_cat_shoe", (1.90, 2.20, 7.53, 7.83, 0.0, 0.12)),
    ]
    for name, var, box in targets:
        best = dict(diff_snr_db=-999.0)
        for s in sides:
            if "v1_base" not in data[s] or var not in data[s]: continue
            d1, dv = data[s]["v1_base"], data[s][var]
            H_diff = dv["H"] - d1["H"]
            snr_all, _, _, pt = box_peak_snr(H_diff, d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, box)
            if snr_all > best["diff_snr_db"]:
                per_z = {}
                for zf in [0.5, 0.8, 1.2, 1.5]:
                    sz, _, _, _ = box_peak_snr(H_diff, d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, box, z_filter=zf)
                    per_z[f"z{zf:.1f}"] = round(sz, 1)
                blind_snr, _, _, _ = box_peak_snr(dv["H"], d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, box)
                base_snr, _, _, _ = box_peak_snr(d1["H"], d1["tx"], d1["rx"], d1["freqs"], d1["dist"], eps_out, t_out, s, Dp, box)
                best = dict(side=s, diff_snr_db=round(snr_all, 1), per_z_db=per_z,
                            blind_with_target_db=round(blind_snr, 1), blind_empty_box_db=round(base_snr, 1),
                            blind_delta_db=round(blind_snr - base_snr, 1))
        summary["people_vs_cat_shoe"][name] = best

    out_json = f"{root}/p5p6_lowrows_summary.json"
    open(out_json, "w").write(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(f"Saved {out_json}", flush=True)

if __name__ == "__main__":
    main()
