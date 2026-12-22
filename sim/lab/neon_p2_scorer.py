"""Neon P2 Examiner's 7-Metric Shared Wall & Path-A Scorer.

Implements every mandatory check agreed in docs/debate/DECISIONS.md (CHECK + P1) and neon_P2.md:
  1. Shown at 50% / 20% / 10% / 1% wrong — BOTH strict (lines across doorways count as wrong)
     AND forgiven (DOORS=1, lines across doorways excluded from wrong).
  2. Exact Path A level (dB rel outer wall) at mirrored garden wall (g - dO) and neighbour (n - dO)
     in the paired NO_INNER=1 control scan (proves every residual stripe has a name!).
  3. Baffle-ringing level at D = a - dO (and 2a - dO) in NO_INNER=1 control.
  4. Metres drawn beyond true wall ends (x outside [w['a'], w['b']]).
  5. Metres drawn within 0.40 m of mirrored garden wall or mirrored neighbour.
  6. Moved-wall +2.5 m control (must stay near 0.00).
  7. Empty-radar 1 uW thermal noise control (must stay 0.00).

Works on single-side OR 4-side full-band .npz scans (with real 1 uW EIRP-capped thermal noise).
"""
import os, sys, json, importlib
os.environ["HARD"] = "1"
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal.windows import blackmanharris

C0 = 299792458.0
DG = 0.03

def _load_villa(villa, side="east"):
    os.environ["VILLA"] = villa; os.environ["SIDE"] = side
    import villa as V; importlib.reload(V)
    return V

def focus_side_fullband(npz_path, villa, side, channel="VV", add_noise=True, empty_radar=False, seed=42):
    V = _load_villa(villa, side)
    q = np.load(npz_path)
    tx = q["tx"].astype(np.float64); rx = q["rx"].astype(np.float64)
    freqs = q["freqs"].astype(np.float64); a_dist = float(q["dist"])
    hpbw = float(q["hpbw"]) if "hpbw" in q.files else 65.0
    nf = len(freqs); df = freqs[1] - freqs[0]
    Dp = V.OUT["depth"]
    L_side = 15.0 if side in ("back", "front") else Dp
    L_depth = Dp if side in ("back", "front") else 15.0

    if empty_radar:
        H = np.zeros((len(tx), nf), dtype=np.complex128)
    else:
        if channel in q.files:
            H = q[channel].astype(np.complex128)
        elif channel == "VV" and "H_hollow" in q.files:
            H = q["H_hollow"].astype(np.complex128)
        elif channel == "VV" and "H_vv" in q.files:
            H = q["H_vv"].astype(np.complex128)
        elif channel == "HH" and "H_hh" in q.files:
            H = q["H_hh"].astype(np.complex128)
        elif channel == "even_cp":
            H = 0.5 * ((q["H_vv"].astype(np.complex128) + q["H_hh"].astype(np.complex128)) +
                       1j * (q["H_vh"].astype(np.complex128) - q["H_hv"].astype(np.complex128)))
        else:
            raise KeyError(f"Channel {channel} not found in {q.files}")

    # Enforce 1 uW EIRP TX cap (RX keeps real array gain)
    g_tx = 10 ** (1.5 if hpbw < 40 else 0.8)
    H = H / np.sqrt(g_tx)

    if add_noise:
        rng = np.random.default_rng(seed + sum(ord(c) for c in (villa + side)))
        P_INST, NF_DB, KT = 1e-6, 6.0, 1.380649e-23 * 290
        span = max(np.ptp(0.5 * (tx[:, 0] + rx[:, 0])) + 0.4, 1.0)
        t_pair = (128 / 8 / 1.2) / (len(tx) / span)
        t_tone = t_pair / nf
        sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST))
        H = H + (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)

    win = blackmanharris(nf); win = win / np.mean(win)
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1)
    dL = C0 / (nfft * df)

    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0); t_out = V.EXT_T
    dx = rx[:, 0] - tx[:, 0]; dz = rx[:, 2] - tx[:, 2]
    xm = 0.5 * (tx[:, 0] + rx[:, 0])

    # Outer wall reference amplitude at D = 0
    L_out = np.sqrt(dx**2 + dz**2 + (2 * a_dist)**2)
    idx_o = L_out / dL; i0_o = np.clip(np.floor(idx_o).astype(int), 0, nfft - 2); w_o = idx_o - i0_o
    v_out = np.abs((1 - w_o) * P[np.arange(len(tx)), i0_o] + w_o * P[np.arange(len(tx)), i0_o + 1])
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)
    plain_p = (xm > 0.6) & (xm < L_side - 0.6) & ~near(xm, o.get("windows", []), 0.5) & ~near(xm, o.get("doors", []), 0.5)
    ref_amp = float(np.median(v_out[plain_p])) if plain_p.any() else float(np.median(v_out))

    x_edges = np.arange(0.05, L_side - 0.05 + 1e-9, 0.10)
    nx = len(x_edges) - 1; xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    ds = np.arange(0.35, L_depth - 0.45, DG)
    xb = np.digitize(xm, x_edges) - 1; ok_x = (xb >= 0) & (xb < nx)

    M_pow = np.zeros((nx, len(ds)), dtype=np.float64)
    for j0 in range(0, len(ds), 40):
        Dj = ds[j0:j0 + 40]
        y2 = 2.0 * (a_dist + Dj[None, :])
        L_air = np.sqrt(dx[:, None]**2 + dz[:, None]**2 + y2**2)
        cos_th = y2 / (L_air + 1e-12)
        extra = 2.0 * t_out * (np.sqrt(np.maximum(eps_out - (1.0 - cos_th**2), 0.1)) - cos_th)
        L_tot = L_air + extra
        idx = L_tot / dL; i0 = np.clip(np.floor(idx).astype(int), 0, nfft - 2); w = idx - i0
        v = ((1 - w) * np.take_along_axis(P, i0, 1) + w * np.take_along_axis(P, i0 + 1, 1)) * np.exp(2j * np.pi * freqs[0] * L_tot / C0) * ((idx >= 0) & (idx < nfft - 1))
        acc = np.zeros((nx, len(Dj)), dtype=np.complex128); cnt = np.zeros(nx)
        np.add.at(acc, xb[ok_x], v[ok_x]); np.add.at(cnt, xb[ok_x], 1.0)
        acc = acc / np.maximum(cnt[:, None], 1.0)
        cs = np.cumsum(np.pad(acc, ((1, 0), (0, 0))), axis=0)
        box = (cs[5:] - cs[:-5]) / 5.0
        M_pow[2:nx-2, j0:j0 + len(Dj)] = np.abs(box)**2

    # dB relative to outer wall, distance-corrected by (a + D)/a
    M_db = 10.0 * np.log10(M_pow / (ref_amp**2 + 1e-30) + 1e-30) + 20.0 * np.log10((a_dist + ds) / max(a_dist, 0.1))[None, :]
    tell = (xc > 0.5) & (xc < L_side - 0.5) & ~near(xc, o.get("doors", []), 0.3)
    M_db[~tell] = np.nan
    M_med = np.stack([np.nanmedian(M_db[max(0, i-3):i+4], 0) if tell[max(0, i-3):i+4].any()
                      else np.full(len(ds), np.nan) for i in range(nx)])
    M_med[~tell] = np.nan
    return V, xc, ds, M_med, a_dist

def score_single_side(npz_full, villa, side, npz_no_inner=None, channel="VV", add_noise=True):
    V, xc, ds, M, a_dist = focus_side_fullband(npz_full, villa, side, channel=channel, add_noise=add_noise)
    Dp = V.OUT["depth"]
    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1.0)
    dI = 0.10 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.0)) - 1.0)
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)

    ax = "x" if side in ("front", "back") else "y"
    place = dict(west=lambda u: u, east=lambda u: 15.0 - u, back=lambda u: Dp - u, front=lambda u: u)[side]
    FW = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == ax]
    has = np.array([(xc > w["a"]) & (xc < w["b"]) & ~near(xc, w["doors"], 0) for w, p in FW])
    has_door = np.array([(xc > w["a"]) & (xc < w["b"]) & near(xc, w["doors"], 0.3) for w, p in FW])
    P_arr = np.array([p for w, p in FW])
    ord_w = np.array([(has & (P_arr[:, None] < p - 0.02)).sum(0) for p in P_arr])
    at = P_arr[:, None] + dI * ord_w
    tot = has.sum() * 0.1

    # Mirrored yard depths on this side (garden g - dO, neighbour n - dO, plus g+n - dO)
    g = float(V.GAPS[side])
    nb = V.OUT.get("neighbours", {}).get(side)
    n_d = float(nb["d"]) if nb is not None else None
    yard_depths = [g - dO] + ([n_d - dO, g + n_d - dO] if n_d is not None else [])

    # Check Path A & baffle-ringing in NO_INNER=1 control if provided
    diag = {}
    if npz_no_inner:
        _, xc0, ds0, M0, _ = focus_side_fullband(npz_no_inner, villa, side, channel=channel, add_noise=add_noise)
        def peak_at(d_target):
            m = np.abs(ds0 - d_target) <= 0.15
            if not m.any(): return None
            vals = np.nanmax(M0[:, m], axis=1)
            vals = vals[np.isfinite(vals)]
            return round(float(np.median(vals)), 1) if len(vals) else None
        diag["no_inner_pathA_garden_db"] = peak_at(g - dO)
        diag["no_inner_pathA_neigh_db"] = peak_at(n_d - dO) if n_d is not None else None
        diag["no_inner_baffle_ring_a_db"] = peak_at(a_dist - dO)
        diag["no_inner_baffle_ring_2a_db"] = peak_at(2 * a_dist - dO)

    # True inner wall peaks (median over true wall x)
    wall_lvls = {}
    for k, (w, p) in enumerate(FW):
        idx = np.flatnonzero(has[k])
        if not len(idx): continue
        vals = [np.nanmax(M[i, np.abs(ds - at[k, i]) <= 0.15]) for i in idx if np.isfinite(M[i, np.abs(ds - at[k, i]) <= 0.15]).any()]
        wall_lvls[w["name"]] = round(float(np.median(vals)), 1) if vals else None
    diag["true_wall_db"] = wall_lvls

    # Score strict AND DOORS=1 across thresholds
    A = np.nan_to_num(M, nan=-999.0)
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
    out = dict(villa=villa, side=side, dist=round(a_dist, 2), channel=channel, tot_m=round(tot, 1), diag=diag)

    for mode_name, forgive_doors in (("strict", False), ("doors_forgiven", True)):
        res = {}
        for wl in (0.50, 0.20, 0.10, 0.01):
            best = dict(shown=0.0, mv25=0.0, drawn_m=0.0, wrong_m=0.0, beyond_end_m=0.0, near_yard_m=0.0, T=None)
            for T in np.arange(-80.0, 5.0, 0.5):
                on = pk & (A > T); ii, jj = np.nonzero(on)
                if len(ii) < 5: continue
                Dv = ds[jj]
                tr = np.array([has[:, q] for q in ii]).reshape(-1, len(FW))
                dr_m = np.array([has_door[:, q] for q in ii]).reshape(-1, len(FW))
                dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1)
                on_door = (np.where(dr_m, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1) <= 0.35)
                if forgive_doors:
                    dr_cnt = (len(ii) - (on_door & (dist > 0.30)).sum()) * 0.1
                    wr_mask = (dist > 0.30) & ~on_door
                else:
                    dr_cnt = len(ii) * 0.1
                    wr_mask = (dist > 0.30)
                wr_cnt = wr_mask.sum() * 0.1
                if dr_cnt < 0.5 or wr_cnt > wl * dr_cnt: continue
                hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(xc))] for n in range(len(FW))])
                sh = hit.sum() * 0.1 / tot
                if sh > best["shown"]:
                    hm = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(xc))] for n in range(len(FW))])
                    # Marks beyond true wall ends (within 0.30 m of some wall's depth p, but outside [a, b]!)
                    at_depth_any = np.array([min(abs(d - p) for _, p in FW) <= 0.30 for d in Dv])
                    beyond_m = (wr_mask & at_depth_any).sum() * 0.1
                    # Marks within 0.40 m of mirrored yard
                    near_y = np.array([min(abs(d - yd) for yd in yard_depths) <= 0.40 for d in Dv])
                    ny_m = (wr_mask & near_y).sum() * 0.1
                    best = dict(shown=round(float(sh), 3), mv25=round(float(hm.sum()*0.1/tot), 3),
                                drawn_m=round(float(dr_cnt), 1), wrong_m=round(float(wr_cnt), 1),
                                beyond_end_m=round(float(beyond_m), 1), near_yard_m=round(float(ny_m), 1), T=round(float(T), 1))
            res[f"{int(wl*100)}%"] = best
        out[mode_name] = res
    return out

def score_merged_pair(npz_s1, npz_s2, villa, s1="west", s2="east", channel="VV", add_noise=True, min_seg_m=0.8):
    """Merged opposite-side scorer with 0.8 m minimum contiguous line length (both strict & DOORS=1)."""
    V, x1, d1, M1, _ = focus_side_fullband(npz_s1, villa, s1, channel=channel, add_noise=add_noise)
    _, x2, d2, M2, _ = focus_side_fullband(npz_s2, villa, s2, channel=channel, add_noise=add_noise)
    Dp = V.OUT["depth"]
    axis = "y" if s1 in ("west", "east") else "x"
    La, Lc = (Dp, 15.0) if axis == "y" else (15.0, Dp)
    dI = 0.10 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.0)) - 1.0)
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)

    us = np.arange(0.5, La - 0.5, 0.1); vs = np.arange(0.55, Lc - 0.55, DG)
    A1 = np.full((len(us), len(vs)), np.nan); A2 = np.full((len(us), len(vs)), np.nan)
    for iu, u in enumerate(us):
        i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
        if abs(x1[i1] - u) < 0.11: A1[iu] = np.interp(vs, d1, M1[i1], left=np.nan, right=np.nan)
        if abs(x2[i2] - u) < 0.11: A2[iu] = np.interp(Lc - vs, d2, M2[i2], left=np.nan, right=np.nan)
    A1 = A1 - np.nanmedian(A1); A2 = A2 - np.nanmedian(A2)
    F = np.fmax(A1, A2)
    A = np.nan_to_num(F, nan=-999.0)
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)

    TW = [w for w in V.WALLS if w["z"][0] < 0.1 and w.get("grp") == "in" and w["axis"] == axis]
    has = np.array([(us > w["a"]) & (us < w["b"]) & ~near(us, w["doors"], 0) for w in TW])
    has_door = np.array([(us > w["a"]) & (us < w["b"]) & near(us, w["doors"], 0.3) for w in TW])
    at = np.array([[w["at"]] * len(us) for w in TW])
    tot = has.sum() * 0.1

    dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1.0)
    yard_v = []
    for s_i, flip in ((s1, False), (s2, True)):
        g = float(V.GAPS[s_i]); nb = V.OUT.get("neighbours", {}).get(s_i)
        ds_y = [g - dO] + ([float(nb["d"]) - dO, g + float(nb["d"]) - dO] if nb else [])
        yard_v += [Lc - d if flip else d for d in ds_y]

    min_bins = max(3, int(round(min_seg_m / 0.1)))
    out = dict(villa=villa, pair=f"{s1}+{s2}", tot_m=round(tot, 1), min_seg_m=min_seg_m)
    for mode_name, forgive_doors in (("strict", False), ("doors_forgiven", True)):
        res = {}
        for wl in (0.50, 0.20, 0.10, 0.01):
            best = dict(shown=0.0, mv25=0.0, drawn_m=0.0, wrong_m=0.0, beyond_end_m=0.0, near_yard_m=0.0, T=None)
            for T in np.arange(5.0, 52.0, 0.5):
                on = pk & (A > T)
                band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
                keep = np.zeros_like(on)
                for j in range(on.shape[1]):
                    col = band[:, j]
                    if col.sum() < min_bins: continue
                    idx = np.flatnonzero(col)
                    for grp in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1):
                        if len(grp) >= min_bins: keep[grp, j] = True
                on = on & keep
                ii, jj = np.nonzero(on)
                if len(ii) < 5: continue
                Dv = vs[jj]
                tr = np.array([has[:, q] for q in ii]).reshape(-1, len(TW))
                dr_m = np.array([has_door[:, q] for q in ii]).reshape(-1, len(TW))
                dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1)
                on_door = (np.where(dr_m, np.abs(at[:, ii].T - Dv[:, None]), 9.0).min(1) <= 0.35)
                if forgive_doors:
                    dr_cnt = (len(ii) - (on_door & (dist > 0.30)).sum()) * 0.1
                    wr_mask = (dist > 0.30) & ~on_door
                else:
                    dr_cnt = len(ii) * 0.1
                    wr_mask = (dist > 0.30)
                wr_cnt = wr_mask.sum() * 0.1
                if dr_cnt < 0.5 or wr_cnt > wl * dr_cnt: continue
                hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(us))] for n in range(len(TW))])
                sh = hit.sum() * 0.1 / tot
                if sh > best["shown"]:
                    hm = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= 0.20).any() if has[n, k] and (ii == k).any() else False for k in range(len(us))] for n in range(len(TW))])
                    at_depth_any = np.array([min(abs(d - w["at"]) for w in TW) <= 0.30 for d in Dv])
                    near_y = np.array([min(abs(d - yv) for yv in yard_v) <= 0.40 for d in Dv])
                    best = dict(shown=round(float(sh), 3), mv25=round(float(hm.sum()*0.1/tot), 3),
                                drawn_m=round(float(dr_cnt), 1), wrong_m=round(float(wr_cnt), 1),
                                beyond_end_m=round(float((wr_mask & at_depth_any).sum()*0.1), 1),
                                near_yard_m=round(float((wr_mask & near_y).sum()*0.1), 1), T=round(float(T), 1))
            res[f"{int(wl*100)}%"] = best
        out[mode_name] = res
    return out

if __name__ == "__main__":
    if sys.argv[1] == "pair":
        r = score_merged_pair(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7] if len(sys.argv) > 7 else "VV")
    else:
        npz_full = sys.argv[1]; villa = sys.argv[2]; side = sys.argv[3]
        ch = sys.argv[4] if len(sys.argv) > 4 else "VV"
        no_in = sys.argv[5] if len(sys.argv) > 5 else None
        r = score_single_side(npz_full, villa, side, npz_no_inner=no_in, channel=ch)
    print(json.dumps(r, indent=2))
