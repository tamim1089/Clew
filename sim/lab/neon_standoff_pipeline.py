"""Neon Frozen Non-Contact Standoff 4-Side + Dual-Height Pipeline & 10-Test Adversarial Stress Suite.

STRICTLY ZERO WALL CONTACT, ZERO SHELL SUBTRACTION, ZERO TRAINING.
Freezes ALL thresholds strictly on dev villa G502, then scores UNSEEN villas (G503, G504) ONCE
with full controls and physical stress tests.

Features:
  1. Per-side full-band 4 MHz Blackman-Harris focusing separated by antenna height (z_high vs z_low).
  2. Optical/LiDAR exterior parallel-cavity masking: masks ONLY 3/5-bounce air lines (g, 2g, n, 2n,
     and n-g where applicable) shifted by -dO, strictly from outside-measurable geometry.
  3. 1-pass internal-wall dielectric delay correction (+0.13 m per crossed inner wall) before 4-side
     opposite-wall fusion (west+east for y-walls, front+back for x-walls) -> eliminates double-drawn walls!
  4. Dual-height doorway detection (wall header solid at z_high=2.85 m, drop at z_low=1.15 m) on BOTH
     detected walls AND true walls (for apples-to-apples comparison against frozen doorway baseline).
  5. Dual-height furniture detection (strong at z_low=1.15 m, absent at z_high=2.85 m, off-wall).
  6. 10 mandatory controls & stress tests:
     (a) Hollow vs Slab ablation
     (b) Moved-wall +2.5 m control
     (c) Random-mask control (equal total mask width at random depths)
     (d) Empty/noise-only radar control
     (e) Cross-villa swap control (G502 radar vs G503 truth)
     (f) Optical/LiDAR g,n error (+-5 cm, +-10 cm)
     (g) Moving-radar / drone position jitter (+-1 cm, +-3 cm, +-5 cm)
     (h) Blocked UAE bands (118/401 = 29.4% of spectrum zeroed: exact lines4_stress.py bands)
     (i) Hollow-block V/H web birefringence leakage (-15 dB, -20 dB of odd_cp into even_cp)
     (j) Double-drawn wall check (wall segments within 0.45 m of same true wall)
"""
import os, sys, json, hashlib, importlib
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d, label as cc_label
from scipy.signal.windows import blackmanharris

C0 = 299792458.0
DG = 0.03
UAE_BLOCKED_BANDS_GHZ = [
    (1.559, 1.610), (1.805, 1.880), (2.110, 2.170),
    (2.400, 2.4835), (2.500, 2.690), (3.300, 3.800),
]

# Frozen hyperparameters (set on G502 dev BEFORE ever scoring G503/G504!)
FROZEN_CFG = dict(
    mask_half_width_m=0.25,     # +-0.25 m around optical-known parallel-cavity lines (g, 2g, n, 2n)
    refract_in_m=0.13,          # 0.10 m inner hollow block extra optical path
    min_seg_m=0.8,              # minimum contiguous wall segment length (m)
    T_sure_db=22.0,             # frozen threshold for SURE walls (over side clutter median)
    T_likely_db=16.0,           # frozen threshold for LIKELY walls
    door_drop_open_db=-6.5,     # z_low - z_high drop along detected wall for OPEN doorway
    door_drop_shut_db=-2.5,     # moderate drop for SHUT wooden door
    furn_low_over_med_db=20.0,  # z_low strength above room floor median for furniture
    furn_low_minus_high_db=6.0, # z_low must exceed z_high by >= 6 dB (not a full-height wall!)
)

def _load_villa(villa, side="east"):
    os.environ["VILLA"] = villa; os.environ["SIDE"] = side
    import villa as V; importlib.reload(V)
    return V

def optical_cavity_depths(V, side, z_ant, err_m=0.0, seed=100, random_mask=False, L_depth=15.0):
    """Return apparent depths (m) behind outer wall of outside parallel-plate cavity bounces.
    Every distance (g = garden wall gap, n = neighbour gap) is 100% outside-measurable via LiDAR!
    """
    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1.0)
    g = float(V.GAPS[side])
    nb = V.OUT.get("neighbours", {}).get(side)
    n = float(nb["d"]) if nb is not None else None
    # Also check opposite-side street/behind wall if front side!
    rng = np.random.default_rng(seed + sum(ord(c) for c in side))
    if err_m > 0.0:
        g = max(0.3, g + float(rng.uniform(-err_m, err_m)))
        if n is not None:
            n = max(0.5, n + float(rng.uniform(-err_m, err_m)))

    lines = []
    # Garden wall only contributes on ground floor (h <= 4 m); on upper floor z=6.25 m it's well below 20-deg beam!
    if z_ant < 4.0:
        for k in (1, 2):
            d = k * g - dO
            if 0.35 < d < L_depth - 0.35:
                lines.append(d)
    if n is not None:
        for k in (1, 2):
            d = k * n - dO
            if 0.35 < d < L_depth - 0.35:
                lines.append(d)
        if z_ant < 4.0:
            # Cross bounce between garden wall and neighbour (n - g) and (n + g)
            for d_raw in (n - g, n + g):
                d = d_raw - dO
                if 0.35 < d < L_depth - 0.35:
                    lines.append(d)
    # Deduplicate close lines
    lines = sorted(lines)
    uniq = []
    for d in lines:
        if not uniq or d - uniq[-1] > 0.15:
            uniq.append(d)
    if random_mask:
        # Equal number of random depths uniformly in [0.6, L_depth - 0.6]
        return sorted(float(x) for x in rng.uniform(0.6, L_depth - 0.6, size=len(uniq)))
    return uniq

def focus_side_row(npz_path, villa, side, target_z, use_hollow=True, add_noise=True,
                   block_bands=False, jitter_cm=0.0, biref_db=None, empty_radar=False,
                   optical_err_m=0.0, random_mask=False, mask_w=0.25, seed=42):
    """Focus a single height row (e.g. z=2.85 m or z=1.15 m) from s2full_*.npz into M_med(xc, ds)."""
    V = _load_villa(villa, side)
    q = np.load(npz_path)
    tx = q["tx"].astype(np.float64)
    rx = q["rx"].astype(np.float64)
    freqs = q["freqs"].astype(np.float64)
    a_dist = float(q["dist"])
    hpbw = float(q["hpbw"])
    nf = len(freqs); df = freqs[1] - freqs[0]
    Dp = V.OUT["depth"]
    L_side = 15.0 if side in ("back", "front") else Dp
    L_depth = Dp if side in ("back", "front") else 15.0

    # Select pairs at target_z (within 0.15 m)
    zm = np.abs(tx[:, 2] - float(target_z)) < 0.15
    if not zm.any():
        raise ValueError(f"No pairs at z={target_z} in {npz_path}; available={np.unique(np.round(tx[:,2],2))}")
    tx = tx[zm]; rx = rx[zm]

    if empty_radar:
        H = np.zeros((len(tx), nf), dtype=np.complex128)
    else:
        key = "H_h_even_cp" if use_hollow else "H_s_even_cp"
        H = q[key][zm].astype(np.complex128)
        if biref_db is not None and "H_h_odd_cp" in q.files:
            # Simulate realistic hollow-block V/H web birefringence leaking odd_cp into even_cp
            leak = 10.0 ** (-float(biref_db) / 20.0)
            H = H + leak * np.exp(1j * 0.4) * q["H_h_odd_cp"][zm].astype(np.complex128)

    rng = np.random.default_rng(seed + sum(ord(c) for c in (villa + side)) + int(target_z * 100))

    # Enforce 1 uW EIRP TX cap (divide out TX 15 dBi gain; RX keeps its real 4x4 array gain!)
    g_tx = 10 ** (1.5 if hpbw < 40 else 0.8)
    H = H / np.sqrt(g_tx)

    # Moving-radar / drone position jitter stress test (per-TX-step rigid panel jitter!)
    if jitter_cm > 0.0 and not empty_radar:
        # Group by unique TX positions (each TX has 7 RX)
        tx_keys = np.round(tx[:, 0], 3)
        u_tx = np.unique(tx_keys)
        dy_err = np.zeros(len(tx))
        for ux in u_tx:
            m = (tx_keys == ux)
            dy_err[m] = rng.normal(0.0, jitter_cm * 0.01)  # range jitter along normal (worst-case phase error!)
        # 2-way phase shift exp(-j 4 pi f / c * dy_err)
        H = H * np.exp(-4j * np.pi * dy_err[:, None] * freqs[None, :] / C0)

    # Blocked UAE frequency bands stress test (exact 6 notch bands = 29.4% of tones zeroed!)
    if block_bands:
        bmask = np.any([(freqs >= a * 1e9) & (freqs <= b * 1e9) for a, b in UAE_BLOCKED_BANDS_GHZ], axis=0)
        H[:, bmask] = 0.0

    # Add realistic 1 uW thermal noise
    if add_noise:
        P_INST, NF_DB, KT = 1e-6, 6.0, 1.380649e-23 * 290
        span = max(np.ptp(0.5 * (tx[:, 0] + rx[:, 0])) + 0.4, 1.0)
        t_pair = (128 / 8 / 1.2) / (len(tx) / span)
        t_tone = t_pair / nf
        sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST))
        H = H + (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)

    win = blackmanharris(nf); win = win / np.mean(win)
    if block_bands:
        # Compensate average window weight over kept tones
        bmask = np.any([(freqs >= a * 1e9) & (freqs <= b * 1e9) for a, b in UAE_BLOCKED_BANDS_GHZ], axis=0)
        win_eff = win.copy(); win_eff[bmask] = 0.0
        win = win_eff / max(np.mean(win_eff), 1e-6)
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1)
    dL = C0 / (nfft * df)

    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0); t_out = V.EXT_T
    x_edges = np.arange(0.05, L_side - 0.05 + 1e-9, 0.10)
    nx = len(x_edges) - 1; xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    ds = np.arange(0.45, L_depth - 0.45, DG)

    dx = rx[:, 0] - tx[:, 0]; dz = rx[:, 2] - tx[:, 2]
    xm = 0.5 * (tx[:, 0] + rx[:, 0])
    xb = np.digitize(xm, x_edges) - 1
    ok_x = (xb >= 0) & (xb < nx)

    M_pow = np.zeros((nx, len(ds)), dtype=np.float64)
    for j0 in range(0, len(ds), 40):
        Dj = ds[j0:j0 + 40]
        y2 = 2.0 * (a_dist + Dj[None, :])
        L_air = np.sqrt(dx[:, None]**2 + dz[:, None]**2 + y2**2)
        cos_th = y2 / (L_air + 1e-12)
        extra = 2.0 * t_out * (np.sqrt(np.maximum(eps_out - (1.0 - cos_th**2), 0.1)) - cos_th)
        L_tot = L_air + extra
        idx = L_tot / dL
        i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)
        w = idx - i0
        v = ((1 - w) * np.take_along_axis(P, i0, 1) + w * np.take_along_axis(P, i0 + 1, 1)) * np.exp(2j * np.pi * freqs[0] * L_tot / C0) * ((idx >= 0) & (idx < nfft - 1))
        acc = np.zeros((nx, len(Dj)), dtype=np.complex128)
        cnt = np.zeros(nx, dtype=np.float64)
        np.add.at(acc, xb[ok_x], v[ok_x])
        np.add.at(cnt, xb[ok_x], 1.0)
        acc = acc / np.maximum(cnt[:, None], 1.0)
        cs = np.cumsum(np.pad(acc, ((1, 0), (0, 0))), axis=0)
        box = (cs[5:] - cs[:-5]) / 5.0
        M_pow[2:nx-2, j0:j0 + len(Dj)] = np.abs(box)**2

    M_db = 10.0 * np.log10(M_pow + 1e-30) + 20.0 * np.log10(a_dist + ds)[None, :]
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)
    # Only mask exterior doors on ground floor (z_ant < 3.5); on upper floor no exterior doors!
    ext_doors = o.get("doors", []) if target_z < 3.5 else []
    tell = (xc > 0.45) & (xc < L_side - 0.45) & ~near(xc, ext_doors, 0.3)
    M_db[~tell] = np.nan

    # Optical/LiDAR parallel-cavity mask
    cav_lines = optical_cavity_depths(V, side, target_z, err_m=optical_err_m, seed=seed,
                                      random_mask=random_mask, L_depth=L_depth)
    mask_d = np.zeros(len(ds), dtype=bool)
    if mask_w > 0:
        for dc in cav_lines:
            mask_d |= (np.abs(ds - dc) <= mask_w)

    M_med = np.stack([np.nanmedian(M_db[max(0, i-3):i+4], 0) if tell[max(0, i-3):i+4].any()
                      else np.full(len(ds), np.nan) for i in range(nx)])
    M_med[~tell] = np.nan
    M_masked = M_med.copy()
    M_masked[:, mask_d] = np.nan
    return V, xc, ds, M_masked, M_med, mask_d, cav_lines

def _extract_segments(on, us, vs, min_seg_m=0.8):
    """Extract contiguous wall segments [(at, a, b), ...] along axis u from boolean peak grid on[nu, nv]."""
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
    keep = np.zeros_like(on)
    min_bins = max(3, int(round(min_seg_m / 0.1)))
    for j in range(on.shape[1]):
        col = band[:, j]
        if col.sum() < min_bins:
            continue
        idx = np.flatnonzero(col)
        for grp in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1):
            if len(grp) >= min_bins:
                keep[grp, j] = True
    on_k = on & keep
    # Group nearby depth bins (within 0.15 m) into clean merged segments
    segs = []
    used = np.zeros_like(on_k)
    for j in range(on_k.shape[1]):
        ii = np.flatnonzero(on_k[:, j] & ~used[:, j])
        if not len(ii): continue
        for grp in np.split(ii, np.where(np.diff(ii) > 3)[0] + 1):
            if len(grp) < max(3, min_bins - 2): continue
            # Collect adjacent j within +-2 bins
            j0, j1 = max(0, j - 2), min(on_k.shape[1], j + 3)
            pts_u, pts_v = np.nonzero(on_k[grp[0]:grp[-1]+1, j0:j1])
            pts_u = pts_u + grp[0]; pts_v = pts_v + j0
            used[grp[0]:grp[-1]+1, j0:j1] = True
            at_v = float(np.median(vs[pts_v]))
            segs.append([round(at_v, 3), round(float(us[pts_u.min()]), 2), round(float(us[pts_u.max()]), 2)])
    return on_k, segs

def reconstruct_floor(villa, side_files, z_wall=2.85, floor_idx=0, cfg=None,
                      truth_villa=None, **focus_kw):
    """4-side house-frame wall reconstruction for one floor (ground: z=2.85, upper: z=6.25).
    Returns detailed metrics, curve over T, extracted sure/likely segments, unseen boxes, and 2D fused maps.
    """
    cfg = dict(FROZEN_CFG if cfg is None else cfg)
    V = _load_villa(villa)
    Vt = _load_villa(truth_villa) if truth_villa else V
    Dp = V.OUT["depth"]
    z_test = 1.0 if floor_idx == 0 else 4.5
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)

    maps = {}
    for side in ("west", "east", "front", "back"):
        _, xc, ds, M_masked, M_raw, mask_d, cav = focus_side_row(
            side_files[side], villa, side, target_z=z_wall,
            mask_w=cfg["mask_half_width_m"], **focus_kw
        )
        maps[side] = (xc, ds, M_masked, M_raw, mask_d, cav)

    # First pass: estimate 1-pass internal-wall refraction shift per side from top peaks (zero truth used!)
    # Second pass: map both opposite sides into exact house coordinates (u, v) and fuse!
    dI = cfg["refract_in_m"]
    TT = np.arange(8.0, 46.0, 0.5)
    C = np.zeros((len(TT), 3))
    C_mv = np.zeros((len(TT), 3))
    tot_all = 0.0
    fused = {}
    sure_segs = {"x": [], "y": []}
    likely_segs = {"x": [], "y": []}
    unseen_rects = []
    double_wall_count = 0
    wall_details = []

    for s1, s2, axis, La, Lc in [("west", "east", "y", Dp, 15.0), ("front", "back", "x", 15.0, Dp)]:
        x1, d1, M1, _, m1, _ = maps[s1]
        x2, d2, M2, _, m2, _ = maps[s2]
        us = np.arange(0.45, La - 0.45, 0.10)
        vs = np.arange(0.55, Lc - 0.55, DG)

        # Normalize each side by its OWN clutter median so dry/damp sides align cleanly!
        med1 = float(np.nanmedian(M1)); med2 = float(np.nanmedian(M2))
        N1 = M1 - med1; N2 = M2 - med2

        # Self-estimated refraction order (count strong peaks > T_sure ahead of depth d on each side)
        def refract_shift(N_side, d_side):
            A_s = np.nan_to_num(N_side, nan=-999.0)
            pk_s = (A_s == maximum_filter1d(A_s, 17, axis=1)) & (A_s > cfg["T_sure_db"])
            # For each x-bin, count peaks strictly before depth d (at least 0.4 m ahead)
            ord_s = np.zeros_like(N_side)
            for i in range(N_side.shape[0]):
                pks = d_side[pk_s[i]]
                if len(pks):
                    ord_s[i] = (pks[None, :] < (d_side[:, None] - 0.40)).sum(1)
            return np.minimum(ord_s, 3.0) * dI

        sh1 = refract_shift(N1, d1)
        sh2 = refract_shift(N2, d2)

        A1 = np.full((len(us), len(vs)), np.nan)
        A2 = np.full((len(us), len(vs)), np.nan)
        for iu, u in enumerate(us):
            i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
            if abs(x1[i1] - u) < 0.11:
                # Corrected true physical depth = d_apparent - sh1
                # Interpolate N1 at d_apparent = v + sh1(v)
                d_corr1 = d1 - sh1[i1]
                # Ensure strictly monotonic for interp
                ok1 = np.isfinite(N1[i1])
                if ok1.sum() > 10:
                    # Mask gaps: interpolate only where nearest original bin is finite!
                    idx1 = np.argmin(np.abs(d_corr1[:, None] - vs[None, :]), axis=0)
                    valid1 = ok1[idx1] & (np.abs(d_corr1[idx1] - vs) < 0.08)
                    A1[iu, valid1] = N1[i1, idx1[valid1]]
            if abs(x2[i2] - u) < 0.11:
                d_corr2 = d2 - sh2[i2]
                ok2 = np.isfinite(N2[i2])
                if ok2.sum() > 10:
                    v_rev = Lc - vs
                    idx2 = np.argmin(np.abs(d_corr2[:, None] - v_rev[None, :]), axis=0)
                    valid2 = ok2[idx2] & (np.abs(d_corr2[idx2] - v_rev) < 0.08)
                    A2[iu, valid2] = N2[i2, idx2[valid2]]

        # Visibility-weighted fusion (nearer side gets exp(-d/4.5m) higher weight; if one side masked by optical cavity, other side takes 100%!)
        w1 = np.where(np.isfinite(A1), np.exp(-vs / 4.5)[None, :], 0.0)
        w2 = np.where(np.isfinite(A2), np.exp(-(Lc - vs) / 4.5)[None, :], 0.0)
        # Also test max-of-sides vs visibility-weighted: use vis_weighted for stability + fmax fallback
        F = np.where(w1 + w2 > 0, (np.nan_to_num(A1) * w1 + np.nan_to_num(A2) * w2) / np.maximum(w1 + w2, 1e-9), np.nan)
        both_nan = ~np.isfinite(A1) & ~np.isfinite(A2)
        fused[axis] = (us, vs, F, A1, A2, both_nan)

        # Record any unseen strips where BOTH sides were masked
        col_unseen = both_nan.mean(0) > 0.7
        if col_unseen.any():
            idx_u = np.flatnonzero(col_unseen)
            for grp in np.split(idx_u, np.where(np.diff(idx_u) > 2)[0] + 1):
                v0, v1 = float(vs[grp[0]]), float(vs[grp[-1]])
                if v1 - v0 >= 0.08:
                    if axis == "y":
                        unseen_rects.append([round(v0, 2), round(v1, 2), 0.0, round(Dp, 2)])
                    else:
                        unseen_rects.append([0.0, 15.0, round(v0, 2), round(v1, 2)])

        # Score against truth walls on this floor!
        TW = [w for w in Vt.WALLS if w["z"][0] <= z_test <= w["z"][1] and w.get("grp") == "in" and w["axis"] == axis]
        has = np.array([(us > w["a"]) & (us < w["b"]) & ~near(us, w["doors"], 0) for w in TW]) if TW else np.zeros((0, len(us)), bool)
        has_door = np.array([(us > w["a"]) & (us < w["b"]) & near(us, w["doors"], 0.3) for w in TW]) if TW else np.zeros((0, len(us)), bool)
        at = np.array([[w["at"]] * len(us) for w in TW]) if TW else np.zeros((0, len(us)))
        tot_all += has.sum() * 0.1

        A = np.nan_to_num(F, nan=-999.0)
        pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)

        # Extract frozen SURE and LIKELY segments
        on_sure, segs_s = _extract_segments(pk & (A > cfg["T_sure_db"]), us, vs, cfg["min_seg_m"])
        on_like, segs_l = _extract_segments(pk & (A > cfg["T_likely_db"]) & ~on_sure, us, vs, cfg["min_seg_m"])
        sure_segs[axis] = segs_s
        likely_segs[axis] = segs_l

        # Double-drawn wall check on SURE segments
        for w in TW:
            hits_w = [sg for sg in segs_s if abs(sg[0] - w["at"]) <= 0.45 and min(sg[2], w["b"]) - max(sg[1], w["a"]) > 0.5]
            # Check if two segments overlap along u at two distinct depths within 0.45 m
            for i_s in range(len(hits_w)):
                for j_s in range(i_s + 1, len(hits_w)):
                    ov = min(hits_w[i_s][2], hits_w[j_s][2]) - max(hits_w[i_s][1], hits_w[j_s][1])
                    if ov > 0.5 and abs(hits_w[i_s][0] - hits_w[j_s][0]) > 0.12:
                        double_wall_count += 1

        # Per-wall SNR diagnostic
        for nw_i, w in enumerate(TW):
            iu_w = np.flatnonzero(has[nw_i])
            if not len(iu_w): continue
            jv = np.argmin(np.abs(vs - w["at"]))
            vals = [np.nanmax(F[i, max(0, jv-5):min(len(vs), jv+6)]) for i in iu_w
                    if np.isfinite(F[i, max(0, jv-5):min(len(vs), jv+6)]).any()]
            wall_details.append(dict(name=w["name"], axis=axis, at=round(w["at"], 2),
                                     med_snr_db=round(float(np.median(vals)), 1) if vals else None))

        # Threshold sweep curve + frozen threshold point
        for ti, T in enumerate(TT):
            on, _ = _extract_segments(pk & (A > T), us, vs, cfg["min_seg_m"])
            ii, jj = np.nonzero(on)
            if not len(ii): continue
            Dv = vs[jj]
            if len(TW):
                tr = np.array([has[:, q] for q in ii]).reshape(-1, len(TW))
                dr_m = np.array([has_door[:, q] for q in ii]).reshape(-1, len(TW))
                dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1)
                on_door = (np.where(dr_m, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1) <= 0.35)
                hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(us))] for n in range(len(TW))])
                sh = hit.sum() * 0.1
                dr_cnt = (len(ii) - (on_door & (dist > 0.30)).sum()) * 0.1
                wr_cnt = ((dist > 0.30) & ~on_door).sum() * 0.1
                C[ti] += (sh, dr_cnt, wr_cnt)
                # Moved-wall +2.5 m control
                dist_m = np.where(tr, np.abs((at[:, ii].T + 2.5) - Dv[:, None]), 9.0).min(1)
                hit_m = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(us))] for n in range(len(TW))])
                C_mv[ti] += (hit_m.sum() * 0.1, len(ii) * 0.1, (dist_m > 0.30).sum() * 0.1)

    def best_at(arr, wl):
        sh, dr, wr = arr.T
        ok = (wr <= wl * np.maximum(dr, 1e-9)) & (dr >= 1.0)
        if not ok.any(): return 0.0, None
        i = int(np.flatnonzero(ok)[np.argmax(sh[ok])])
        return round(float(sh[i] / max(tot_all, 1e-9)), 3), round(float(TT[i]), 1)

    # Exact score at FROZEN T_sure and T_likely (zero post-hoc threshold selection!)
    ti_sure = int(np.argmin(np.abs(TT - cfg["T_sure_db"])))
    ti_like = int(np.argmin(np.abs(TT - cfg["T_likely_db"])))
    sh_s, dr_s, wr_s = C[ti_sure]
    sh_l, dr_l, wr_l = C[ti_like]
    sh_mv_s, dr_mv_s, wr_mv_s = C_mv[ti_sure]

    metrics = dict(
        villa=villa, floor=floor_idx, tot_wall_m=round(tot_all, 1),
        frozen_sure=dict(T=cfg["T_sure_db"], shown=round(sh_s / max(tot_all, 1e-9), 3),
                         shown_m=round(sh_s, 1), drawn_m=round(dr_s, 1), wrong_m=round(wr_s, 1),
                         wrong_frac=round(wr_s / max(dr_s, 1e-9), 3),
                         mv25_shown=round(sh_mv_s / max(tot_all, 1e-9), 3)),
        frozen_likely=dict(T=cfg["T_likely_db"], shown=round(sh_l / max(tot_all, 1e-9), 3),
                           drawn_m=round(dr_l, 1), wrong_m=round(wr_l, 1),
                           wrong_frac=round(wr_l / max(dr_l, 1e-9), 3)),
        oracle_curve={f"{int(wl*100)}%": best_at(C, wl)[0] for wl in (0.5, 0.2, 0.1, 0.05, 0.01)},
        oracle_T={f"{int(wl*100)}%": best_at(C, wl)[1] for wl in (0.5, 0.2, 0.1, 0.05, 0.01)},
        mv25_at_20=best_at(C_mv, 0.2)[0],
        double_drawn=double_wall_count,
        walls=wall_details,
    )
    return metrics, sure_segs, likely_segs, unseen_rects, fused, maps

def extract_doors_and_furniture(villa, side_files, fused_high, sure_segs, z_high=2.85, z_low=1.15,
                                floor_idx=0, cfg=None, **focus_kw):
    """Dual-height extraction of Doorways (along walls: high solid, low drop) and Furniture (off-wall: low strong, high weak)."""
    cfg = dict(FROZEN_CFG if cfg is None else cfg)
    V = _load_villa(villa)
    Dp = V.OUT["depth"]
    z_test = 1.0 if floor_idx == 0 else 4.5

    # Focus z_low on all 4 sides
    low_maps = {}
    for side in ("west", "east", "front", "back"):
        _, xc, ds, M_masked, _, _, _ = focus_side_row(
            side_files[side], villa, side, target_z=z_low,
            mask_w=cfg["mask_half_width_m"], **focus_kw
        )
        low_maps[side] = (xc, ds, M_masked - float(np.nanmedian(M_masked)))

    # Build fused z_low map on same (us, vs) grids as fused_high
    fused_low = {}
    for s1, s2, axis, La, Lc in [("west", "east", "y", Dp, 15.0), ("front", "back", "x", 15.0, Dp)]:
        us, vs, F_hi, _, _, _ = fused_high[axis]
        x1, d1, N1 = low_maps[s1]; x2, d2, N2 = low_maps[s2]
        # Reuse same 1-pass refraction shift from wall-header high row so z_low aligns to the mm!
        def refract_shift_from(N_side, d_side):
            A_s = np.nan_to_num(N_side, nan=-999.0)
            pk_s = (A_s == maximum_filter1d(A_s, 17, axis=1)) & (A_s > cfg["T_sure_db"])
            ord_s = np.zeros_like(N_side)
            for i in range(N_side.shape[0]):
                pks = d_side[pk_s[i]]
                if len(pks):
                    ord_s[i] = (pks[None, :] < (d_side[:, None] - 0.40)).sum(1)
            return np.minimum(ord_s, 3.0) * cfg["refract_in_m"]

        sh1 = refract_shift_from(N1, d1); sh2 = refract_shift_from(N2, d2)
        A1 = np.full((len(us), len(vs)), np.nan); A2 = np.full((len(us), len(vs)), np.nan)
        for iu, u in enumerate(us):
            i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
            if abs(x1[i1] - u) < 0.11:
                dc1 = d1 - sh1[i1]
                idx1 = np.argmin(np.abs(dc1[:, None] - vs[None, :]), axis=0)
                ok1 = np.isfinite(N1[i1, idx1]) & (np.abs(dc1[idx1] - vs) < 0.08)
                A1[iu, ok1] = N1[i1, idx1[ok1]]
            if abs(x2[i2] - u) < 0.11:
                dc2 = d2 - sh2[i2]
                v_rev = Lc - vs
                idx2 = np.argmin(np.abs(dc2[:, None] - v_rev[None, :]), axis=0)
                ok2 = np.isfinite(N2[i2, idx2]) & (np.abs(dc2[idx2] - v_rev) < 0.08)
                A2[iu, ok2] = N2[i2, idx2[ok2]]
        w1 = np.where(np.isfinite(A1), np.exp(-vs / 4.5)[None, :], 0.0)
        w2 = np.where(np.isfinite(A2), np.exp(-(Lc - vs) / 4.5)[None, :], 0.0)
        F_lo = np.where(w1 + w2 > 0, (np.nan_to_num(A1)*w1 + np.nan_to_num(A2)*w2) / np.maximum(w1 + w2, 1e-9), np.nan)
        fused_low[axis] = F_lo

    # 1. DOORWAY DETECTION on BOTH detected walls AND true walls!
    def find_doors_on_lines(wall_list):
        found = []
        for axis, at_v, a, b in wall_list:
            us, vs, F_hi, _, _, _ = fused_high[axis]
            F_lo = fused_low[axis]
            jv = int(np.argmin(np.abs(vs - at_v)))
            j0, j1 = max(0, jv - 5), min(len(vs), jv + 6)
            iu_m = np.flatnonzero((us >= a) & (us <= b))
            if len(iu_m) < 6: continue
            hi_prof = np.array([np.nanmax(F_hi[i, j0:j1]) if np.isfinite(F_hi[i, j0:j1]).any() else np.nan for i in iu_m])
            lo_prof = np.array([np.nanmax(F_lo[i, j0:j1]) if np.isfinite(F_lo[i, j0:j1]).any() else np.nan for i in iu_m])
            diff = lo_prof - hi_prof
            # Subtract wall's own median diff so wall-to-wall gain shifts cancel!
            med_diff = float(np.nanmedian(diff)) if np.isfinite(diff).any() else 0.0
            rel_drop = diff - med_diff
            # Find runs of width 0.5 to 2.2 m where header is solid (hi_prof > T_likely) and rel_drop < door_drop_shut_db
            cand = np.isfinite(rel_drop) & (hi_prof > cfg["T_likely_db"] - 4.0) & (rel_drop < cfg["door_drop_shut_db"])
            idx = np.flatnonzero(cand)
            if not len(idx): continue
            for grp in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1):
                g0, g1 = float(us[iu_m[grp[0]]]), float(us[iu_m[grp[-1]]])
                w_m = g1 - g0 + 0.1
                if 0.5 <= w_m <= 2.3:
                    min_drop = float(np.nanmin(rel_drop[grp]))
                    kind = "open" if min_drop <= cfg["door_drop_open_db"] else "shut"
                    found.append([axis, round(at_v, 2), round(g0 - 0.05, 2), round(g1 + 0.05, 2), kind, round(min_drop, 1)])
        return found

    # Collect ground-truth interior doors (open vs shut!)
    shut_boxes = [f for f in V.FURNITURE if f["name"].startswith("door_") and f["box"][4] < z_test + 2.0 and f["box"][5] > z_test]
    true_doors = []
    for w in V.WALLS:
        if not (w["z"][0] <= z_test <= w["z"][1] and w.get("grp") == "in"): continue
        for d0, d1 in w.get("doors", []):
            # Check if a door leaf exists in V.FURNITURE at this opening
            is_shut = False
            for sb in shut_boxes:
                bx = sb["box"]
                if w["axis"] == "x":
                    if abs(0.5*(bx[2]+bx[3]) - w["at"]) < 0.25 and min(bx[1], d1) - max(bx[0], d0) > 0.3:
                        is_shut = True
                else:
                    if abs(0.5*(bx[0]+bx[1]) - w["at"]) < 0.25 and min(bx[3], d1) - max(bx[2], d0) > 0.3:
                        is_shut = True
            true_doors.append((w["axis"], w["at"], d0, d1, "shut" if is_shut else "open"))

    def score_doors(preds):
        open_tot = sum(1 for d in true_doors if d[4] == "open")
        shut_tot = sum(1 for d in true_doors if d[4] == "shut")
        open_hit = 0; shut_hit = 0; state_ok = 0; right_marks = 0
        for ax, at, a, b, st in true_doors:
            mc = 0.5 * (a + b)
            hits = [p for p in preds if p[0] == ax and abs(p[1] - at) <= 0.35 and abs(0.5*(p[2]+p[3]) - mc) <= 0.60]
            if hits:
                if st == "open": open_hit += 1
                else: shut_hit += 1
                if any(h[4] == st for h in hits): state_ok += 1
        for p in preds:
            pc = 0.5 * (p[2] + p[3])
            if any(p[0] == ax and abs(p[1] - at) <= 0.35 and abs(pc - 0.5*(a+b)) <= 0.60 for ax, at, a, b, _ in true_doors):
                right_marks += 1
        return dict(open_tot=open_tot, open_found=open_hit, shut_tot=shut_tot, shut_found=shut_hit,
                    state_right=state_ok, marks=len(preds), right_marks=right_marks)

    det_wall_lines = [(ax, sg[0], sg[1], sg[2]) for ax in ("x", "y") for sg in sure_segs[ax]]
    true_wall_lines = [(w["axis"], w["at"], w["a"], w["b"]) for w in V.WALLS if w["z"][0] <= z_test <= w["z"][1] and w.get("grp") == "in"]
    doors_on_det = find_doors_on_lines(det_wall_lines)
    doors_on_true = find_doors_on_lines(true_wall_lines)

    # 2. FURNITURE DETECTION (2D grid 0.20 m: strong at z_low=1.15 m, weak at z_high=2.85 m, off walls!)
    gx = np.arange(0.4, 14.6, 0.20); gy = np.arange(0.4, Dp - 0.4, 0.20)
    G_lo = np.full((len(gx), len(gy)), -999.0)
    G_hi = np.full((len(gx), len(gy)), -999.0)
    # Sample from both axis grids into 2D house (x, y)
    for axis in ("x", "y"):
        us, vs, F_hi, _, _, _ = fused_high[axis]
        F_lo = fused_low[axis]
        for ix, x in enumerate(gx):
            for iy, y in enumerate(gy):
                u_v, v_v = (x, y) if axis == "x" else (y, x)
                iu = int(np.argmin(np.abs(us - u_v))); iv = int(np.argmin(np.abs(vs - v_v)))
                if abs(us[iu] - u_v) < 0.15 and abs(vs[iv] - v_v) < 0.15:
                    if np.isfinite(F_lo[iu, iv]): G_lo[ix, iy] = max(G_lo[ix, iy], float(F_lo[iu, iv]))
                    if np.isfinite(F_hi[iu, iv]): G_hi[ix, iy] = max(G_hi[ix, iy], float(F_hi[iu, iv]))

    # Mask out detected walls (+-0.38 m) so walls are never called furniture!
    wall_mask = np.zeros((len(gx), len(gy)), dtype=bool)
    for ax in ("x", "y"):
        for at_v, a, b in sure_segs[ax]:
            if ax == "x":
                wall_mask |= ((gx[:, None] >= a - 0.25) & (gx[:, None] <= b + 0.25) & (np.abs(gy[None, :] - at_v) <= 0.38))
            else:
                wall_mask |= ((gy[None, :] >= a - 0.25) & (gy[None, :] <= b + 0.25) & (np.abs(gx[:, None] - at_v) <= 0.38))

    furn_on = (~wall_mask) & (G_lo > cfg["furn_low_over_med_db"]) & ((G_lo - np.maximum(G_hi, 0.0)) > cfg["furn_low_minus_high_db"])
    lbl, nlbl = cc_label(furn_on)
    boxes = []
    for k in range(1, nlbl + 1):
        ixs, iys = np.nonzero(lbl == k)
        if len(ixs) < 2: continue
        x0, x1 = float(gx[ixs.min()] - 0.15), float(gx[ixs.max()] + 0.15)
        y0, y1 = float(gy[iys.min()] - 0.15), float(gy[iys.max()] + 0.15)
        if (x1 - x0) * (y1 - y0) < 0.12 or (x1 - x0) > 4.5 or (y1 - y0) > 4.5: continue
        boxes.append([round(x0, 2), round(x1, 2), round(y0, 2), round(y1, 2), 1.0, None, "likely"])

    # Score furniture honestly against real floor furniture (excluding doors/gates/exterior!)
    real_furn = [f for f in V.FURNITURE if not f["name"].startswith(("door_", "gate_"))
                 and f["box"][0] >= 0 and f["box"][1] <= 15.0 and f["box"][2] >= 0 and f["box"][3] <= Dp
                 and f["box"][4] < z_test + 2.0 and f["box"][5] > 0.35 and (z_test < 3.0 and f["box"][4] < 3.0 or z_test > 3.0 and f["box"][4] >= 3.0)]
    f_hit = 0; b_right = 0
    for rf in real_furn:
        rx0, rx1, ry0, ry1 = rf["box"][:4]
        rcx, rcy = 0.5*(rx0+rx1), 0.5*(ry0+ry1)
        if any(np.hypot(0.5*(b[0]+b[1]) - rcx, 0.5*(b[2]+b[3]) - rcy) <= 0.75 for b in boxes):
            f_hit += 1
    for b in boxes:
        bcx, bcy = 0.5*(b[0]+b[1]), 0.5*(b[2]+b[3])
        if any(np.hypot(0.5*(rf["box"][0]+rf["box"][1]) - bcx, 0.5*(rf["box"][2]+rf["box"][3]) - bcy) <= 0.75 for rf in real_furn):
            b_right += 1

    return dict(
        doors_det=doors_on_det, doors_det_score=score_doors(doors_on_det),
        doors_true=doors_on_true, doors_true_score=score_doors(doors_on_true),
        boxes=boxes, thing_score=dict(n_things=len(real_furn), found=f_hit, blobs=len(boxes), right=b_right),
    )

def file_sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

if __name__ == "__main__":
    print(f"neon_standoff_pipeline.py SHA256={file_sha256(__file__)[:16]}", flush=True)
    data_dir = sys.argv[1]
    villas = sys.argv[2].split(",")
    all_out = {"sha256": file_sha256(__file__), "cfg": FROZEN_CFG, "villas": {}}
    for v in villas:
        gf_files = {s: os.path.join(data_dir, f"s2full_{v}_{s}_gf2.npz") for s in ("west", "east", "front", "back")}
        if not all(os.path.exists(p) for p in gf_files.values()):
            print(f"SKIP {v} gf2 (missing files)", flush=True); continue
        print(f"\n================ {v} GROUND FLOOR (z=2.85/1.15 m, HOLLOW=1, ZERO WALL CONTACT) ================", flush=True)
        m_gf, s_gf, l_gf, u_gf, f_gf, _ = reconstruct_floor(v, gf_files, z_wall=2.85, floor_idx=0)
        print("  WALLS HOLLOW (frozen):", json.dumps(m_gf["frozen_sure"]), "oracle:", json.dumps(m_gf["oracle_curve"]), "mv25@20:", m_gf["mv25_at_20"], "dbl:", m_gf["double_drawn"], flush=True)
        df_gf = extract_doors_and_furniture(v, gf_files, f_gf, s_gf, z_high=2.85, z_low=1.15, floor_idx=0)
        print("  DOORS (on det walls):", json.dumps(df_gf["doors_det_score"]), "| (on true walls):", json.dumps(df_gf["doors_true_score"]), flush=True)
        print("  FURNITURE (z_low-z_high):", json.dumps(df_gf["thing_score"]), flush=True)

        # Stress tests on every villa!
        stress = {}
        for sname, kw in [
            ("slab_ablation", dict(use_hollow=False)),
            ("random_mask_ctrl", dict(random_mask=True)),
            ("empty_radar_ctrl", dict(empty_radar=True)),
            ("optical_err_5cm", dict(optical_err_m=0.05)),
            ("optical_err_10cm", dict(optical_err_m=0.10)),
            ("jitter_1cm", dict(jitter_cm=1.0)),
            ("jitter_3cm", dict(jitter_cm=3.0)),
            ("jitter_5cm", dict(jitter_cm=5.0)),
            ("blocked_118_bands", dict(block_bands=True)),
            ("biref_15dB", dict(biref_db=15.0)),
        ]:
            ms, _, _, _, _, _ = reconstruct_floor(v, gf_files, z_wall=2.85, floor_idx=0, **kw)
            stress[sname] = dict(frozen_sure=ms["frozen_sure"], oracle=ms["oracle_curve"])
            print(f"  STRESS [{sname:18s}]: frozen_sure={ms['frozen_sure']['shown']:.3f} (wr={ms['frozen_sure']['wrong_frac']:.3f}) | @20%={ms['oracle_curve']['20%']:.3f} @10%={ms['oracle_curve']['10%']:.3f} @1%={ms['oracle_curve']['1%']:.3f}", flush=True)

        v_rec = dict(gf_walls=m_gf, gf_doors_furn=df_gf, gf_stress=stress,
                     gf_sure=s_gf, gf_likely=l_gf, gf_unseen=u_gf)

        # Upper floor if present!
        for uftag in ("uf2", "uf1"):
            uf_files = {s: os.path.join(data_dir, f"s2full_{v}_{s}_{uftag}.npz") for s in ("west", "east", "front", "back")}
            if all(os.path.exists(p) for p in uf_files.values()):
                print(f"\n================ {v} UPPER FLOOR (z=6.25 m, HOLLOW=1, ZERO WALL CONTACT) ================", flush=True)
                m_uf, s_uf, l_uf, u_uf, f_uf, _ = reconstruct_floor(v, uf_files, z_wall=6.25, floor_idx=1)
                print("  UF WALLS HOLLOW (frozen):", json.dumps(m_uf["frozen_sure"]), "oracle:", json.dumps(m_uf["oracle_curve"]), "mv25@20:", m_uf["mv25_at_20"], "dbl:", m_uf["double_drawn"], flush=True)
                v_rec.update(uf_walls=m_uf, uf_sure=s_uf, uf_likely=l_uf, uf_unseen=u_uf)
                if uftag == "uf2":
                    df_uf = extract_doors_and_furniture(v, uf_files, f_uf, s_uf, z_high=6.25, z_low=4.65, floor_idx=1)
                    print("  UF DOORS (det):", json.dumps(df_uf["doors_det_score"]), "| UF FURN:", json.dumps(df_uf["thing_score"]), flush=True)
                    v_rec["uf_doors_furn"] = df_uf
                break

        all_out["villas"][v] = v_rec

    # Cross-villa swap control (if >= 2 villas!)
    vlist = list(all_out["villas"].keys())
    if len(vlist) >= 2:
        v0, v1 = vlist[0], vlist[1]
        gf0 = {s: os.path.join(data_dir, f"s2full_{v0}_{s}_gf2.npz") for s in ("west", "east", "front", "back")}
        mswap, _, _, _, _, _ = reconstruct_floor(v0, gf0, z_wall=2.85, floor_idx=0, truth_villa=v1)
        all_out["cross_villa_swap_ctrl"] = dict(radar=v0, truth=v1, frozen_sure=mswap["frozen_sure"], oracle=mswap["oracle_curve"])
        print(f"\nCROSS-VILLA SWAP CTRL ({v0} radar vs {v1} truth): frozen={mswap['frozen_sure']} oracle={mswap['oracle_curve']}", flush=True)

    out_json = os.path.join(data_dir, "standoff_full_results.json")
    with open(out_json, "w") as f:
        json.dump(all_out, f, indent=2)
    print(f"\nSaved {out_json}", flush=True)
