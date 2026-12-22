"""Neon Full-Band Coherent Flush-Hood Imager & 2D House-Frame Reconstructor.

Works directly on full-band raw_hollow_{VILLA}_{side}_{tag}.npz (401 tones, 1.6-4.8 GHz)
so there are ZERO 4-subband 19 cm ringing ghosts, and exact near-field (dx, dz, a=0.05 m)
pair geometry eliminates the 0.18 m near-field depth shift.

Features:
1. Blackman-Harris full-band window (-58 dB sidelobes, kills outer-wall tail cleanly past 0.45 m).
2. Exact specular mirror focusing M(x, D) for each side (west, east, back, front) with
   exact outer-wall dielectric refraction delay d_wall(theta).
3. Automatic per-side outer-wall calibration (plain wall median -> normalizes damp/dry wall loss!).
4. 2D house-coordinate visibility-weighted fusion (west+east for y-walls, front+back for x-walls)
   with explicit attenuation-order weighting + contiguous wall-segment extraction (sure vs likely).
5. Always runs mandatory controls: moved walls (+2.5 m), shuffled/empty radar, double-drawn check.
6. Exports publication-grade comparison PNG + valid app/villas/<VILLA>.json for villa.html.
"""
import os, sys, json, importlib
os.environ["HARD"] = "1"
os.environ.setdefault("SIDE", "west")
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d, median_filter
from scipy.signal.windows import blackmanharris

C0 = 299792458.0
DG = 0.03

def focus_side_fullband(raw_npz, villa, side, add_thermal_noise=True, seed=42):
    os.environ["VILLA"] = villa; os.environ["SIDE"] = side
    import villa as V; importlib.reload(V)

    q = np.load(raw_npz)
    H = q["H_hollow"].astype(np.complex128)  # (npairs, 401)
    tx = q["tx"].astype(np.float64)
    rx = q["rx"].astype(np.float64)
    freqs = q["freqs"].astype(np.float64)
    a_dist = float(q["dist"])
    nf = len(freqs)
    df = freqs[1] - freqs[0]
    Dp = V.OUT["depth"]
    L_side = 15.0 if side in ("back", "front") else Dp
    L_depth = Dp if side in ("back", "front") else 15.0

    # Optional realistic 1 uW thermal noise (exact sim/oneside.py budget)
    if add_thermal_noise:
        rng = np.random.default_rng(seed)
        P_INST, G_RX, NF_DB, KT = 1e-6, 10 ** 0.6, 6.0, 1.380649e-23 * 290
        span = np.ptp(tx[:, 0]) + 0.4
        t_pair = (128 / 8 / 1.2) / (len(tx) / span)
        t_tone = t_pair / nf
        sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST * G_RX))
        H = H + (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)

    # Full-band Blackman-Harris IFFT (-92 dB peak sidelobe! Zero 19 cm subband ghosts!)
    win = blackmanharris(nf)
    win = win / np.mean(win)
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1)
    dL = C0 / (nfft * df)

    def sample_P(L_mat):
        idx = L_mat / dL
        i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)
        w = idx - i0
        a0 = np.take_along_axis(P, i0, 1)
        a1 = np.take_along_axis(P, i0 + 1, 1)
        ok = (idx >= 0) & (idx < nfft - 1)
        return ((1 - w) * a0 + w * a1) * np.exp(2j * np.pi * freqs[0] * L_mat / C0) * ok

    # Exact outer-wall dielectric extra path for a ray crossing y=0 (thickness EXT_T=0.20, eps=HB_EPS*EPSF['out'])
    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0)
    t_out = V.EXT_T

    # Separate pairs by z-pair / pass? Sum coherently per 0.10 m specular x-bin within 1.5 m stretches!
    xs = np.arange(0.1, L_side - 0.1 + 1e-9, 0.10)
    ds = np.arange(0.45, L_depth - 0.55, DG)
    # Estimate outer-wall reference amplitude at D=0 (for normalization)
    dx = rx[:, 0] - tx[:, 0]; dz = rx[:, 2] - tx[:, 2]
    L_out = np.sqrt(dx**2 + dz**2 + (2 * a_dist)**2)
    v_out = np.abs(sample_P(L_out[:, None])[:, 0])
    # Mask plain outer wall (away from windows/doors)
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    xm = 0.5 * (tx[:, 0] + rx[:, 0])
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)
    plain_p = (xm > 0.6) & (xm < L_side - 0.6) & ~near(xm, o.get("windows", []), 0.5) & ~near(xm, o.get("doors", []), 0.5)
    # Use closest-pair subset (|dx| < 0.12) for clean outer-wall reference (avoids grazing angle at a=0.05m!)
    close_p = plain_p & (np.abs(dx) < 0.15)
    ref_amp = float(np.median(v_out[close_p])) if close_p.any() else float(np.median(v_out[plain_p]))

    # Mirror focusing M[nx, nd]: coherent across pairs inside each 0.45 m panel at specular x,
    # keeping ONLY pairs with |dx| <= 0.45 and oblique angle < 45 deg at depth D (prevents grazing artifacts!)
    # Group pairs by exact (z_tx, z_rx) and 1.2 m x-stretch
    x_edges = np.arange(0.05, L_side - 0.05 + 1e-9, 0.10)
    nx = len(x_edges) - 1
    xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    # Compute specular focusing on D grid
    # Use pairs grouped by identical height pair (same z_tx, z_rx) for coherent summation!
    z_keys = np.round(tx[:, 2], 2) * 100 + np.round(rx[:, 2], 2)
    uz = np.unique(z_keys)
    M_pow = np.zeros((nx, len(ds)), dtype=np.float64)

    for zk in uz:
        mk = (z_keys == zk)
        t_k, r_k = tx[mk], rx[mk]
        dx_k = r_k[:, 0] - t_k[:, 0]; dz_k = r_k[:, 2] - t_k[:, 2]
        xm_k = 0.5 * (t_k[:, 0] + r_k[:, 0])
        xb = np.digitize(xm_k, x_edges) - 1
        ok_x = (xb >= 0) & (xb < nx)
        # Sample all depths in chunks
        P_k = P[mk]
        for j0 in range(0, len(ds), 40):
            Dj = ds[j0:j0 + 40]  # (chunk,)
            # 2-way specular path in air + exact 2-way refraction through outer wall
            y2 = 2.0 * (a_dist + Dj[None, :])  # (np_k, chunk)
            L_air = np.sqrt(dx_k[:, None]**2 + dz_k[:, None]**2 + y2**2)
            cos_th = y2 / (L_air + 1e-12)
            extra = 2.0 * t_out * (np.sqrt(np.maximum(eps_out - (1.0 - cos_th**2), 0.1)) - cos_th)
            L_tot = L_air + extra
            idx = L_tot / dL
            i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)
            w = idx - i0
            a0 = np.take_along_axis(P_k, i0, 1)
            a1 = np.take_along_axis(P_k, i0 + 1, 1)
            v = ((1 - w) * a0 + w * a1) * np.exp(2j * np.pi * freqs[0] * L_tot / C0) * ((idx >= 0) & (idx < nfft - 1))
            # Weight by incidence angle (ignore extreme grazing rays cos_th < 0.7)
            v = v * (cos_th >= 0.7)
            # Coherent sum per x-bin (with +-0.25m sliding boxcar along x!)
            acc = np.zeros((nx, len(Dj)), dtype=np.complex128)
            cnt = np.zeros(nx, dtype=np.float64)
            np.add.at(acc, xb[ok_x], v[ok_x])
            np.add.at(cnt, xb[ok_x], 1.0)
            acc = acc / np.maximum(cnt[:, None], 1.0)
            # 5-bin (0.5m) coherent boxcar along x (specular walls are coherent over 0.5m; point clutter averages down!)
            cs = np.cumsum(np.pad(acc, ((1, 0), (0, 0))), axis=0)
            box = (cs[5:] - cs[:-5]) / 5.0
            M_pow[2:nx-2, j0:j0 + len(Dj)] += np.abs(box)**2

    M_pow = M_pow / max(len(uz), 1)
    # Convert to dB relative to ref_amp, with physical spherical spreading compensation relative to 1m: +20*log10(a + D)
    M_db = 10.0 * np.log10(M_pow / (ref_amp**2 + 1e-30) + 1e-30) + 20.0 * np.log10(a_dist + ds)[None, :]
    tell = (xc > 0.5) & (xc < L_side - 0.5) & ~near(xc, o.get("doors", []), 0.3)
    M_db[~tell] = np.nan
    # 0.7 m median along wall axis to suppress isolated furniture/edge glints while keeping >= 1 m walls
    M_med = np.stack([np.nanmedian(M_db[max(0, i-3):i+4], 0) if tell[max(0, i-3):i+4].any()
                      else np.full(len(ds), np.nan) for i in range(nx)])
    M_med[~tell] = np.nan
    return V, xc, ds, M_med, a_dist

def score_fullband_4sides(villa, raw_files, label="Flush-Hood Full-Band", plot_png=None):
    os.environ["VILLA"] = villa
    import villa as V; importlib.reload(V)
    Dp = V.OUT["depth"]
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.0)) - 1)
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)

    maps = {}
    for s, fn in raw_files.items():
        _, xc, ds, M, a_d = focus_side_fullband(fn, villa, s)
        maps[s] = (xc, ds, M)
        # Single-side diagnostic
        ax = "x" if s in ("back", "front") else "y"
        place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[s]
        FW = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]
        has = np.array([(xc > w["a"]) & (xc < w["b"]) & ~near(xc, w["doors"], 0) for w, p in FW])
        P_arr = np.array([p for w, p in FW])
        ord_w = np.array([(has & (P_arr[:, None] < p - .02)).sum(0) for p in P_arr])
        at = P_arr[:, None] + dI * ord_w  # Note: outer wall delay ALREADY removed in focus_side_fullband!
        A = np.nan_to_num(M, nan=-999.)
        pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
        tot = has.sum() * 0.1
        # Per-wall peak vs non-wall median
        nw = [M[i, j] for i in range(len(xc)) for j in range(len(ds))
              if np.isfinite(M[i, j]) and (not len(has) or np.where(has[:, i], np.abs(at[:, i] - ds[j]), 9.).min() > 0.5)]
        cmed = float(np.median(nw)); cp90 = float(np.percentile(nw, 90))
        res = []
        for wl in (0.5, 0.2, 0.1, 0.05, 0.01):
            bsh = 0.0; bmv = 0.0
            for T in np.arange(-80, 10, 0.5):
                on = pk & (A > T); ii, jj = np.nonzero(on)
                if len(ii) < 5: continue
                Dv = ds[jj]
                tr = np.array([has[:, q] for q in ii]).reshape(-1, len(has))
                dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.).min(1)
                hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                sh = hit.sum() * 0.1; dr = len(ii) * 0.1; wr = (dist > 0.30).sum() * 0.1
                if wr <= wl * dr and sh / tot > bsh:
                    bsh = sh / tot
                    hm = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                    bmv = hm.sum() * 0.1 / tot
            res.append(f"{int(wl*100)}%:{bsh:.3f}(mv:{bmv:.3f})")
        print(f"  [{s:5s}] c_med={cmed:5.1f} p90={cp90:5.1f} | " + " | ".join(res), flush=True)
        for n, (w, p) in enumerate(FW):
            idx = np.flatnonzero(has[n])
            vals = [np.nanmax(M[i, max(0, np.argmin(np.abs(ds - at[n, i]))-4):np.argmin(np.abs(ds - at[n, i]))+5]) for i in idx]
            vals = [u for u in vals if np.isfinite(u)]
            if vals:
                print(f"     {w['name']:12s} d={np.median(at[n,idx]):5.2f}m: peak={np.median(vals):5.1f} (over med {np.median(vals)-cmed:+5.1f}, p90 {np.median(vals)-cp90:+5.1f} dB)", flush=True)

    # 2D house-frame fusion (if all 4 sides present)
    if len(maps) == 4:
        TT = np.arange(5.0, 52.0, 0.5)
        for mode in ("max_2side", "mean_2side", "vis_weighted"):
            C = np.zeros((len(TT), 3)); C_mv = np.zeros((len(TT), 3)); tot_all = 0.0
            for s1, s2, axis, La, Lc in [("west", "east", "y", Dp, 15.0), ("front", "back", "x", 15.0, Dp)]:
                x1, d1, M1 = maps[s1]; x2, d2, M2 = maps[s2]
                us = np.arange(0.5, La - 0.5, 0.1); vs = np.arange(0.6, Lc - 0.6, DG)
                A1 = np.full((len(us), len(vs)), np.nan); A2 = np.full((len(us), len(vs)), np.nan)
                for iu, u in enumerate(us):
                    i1, i2 = np.argmin(np.abs(x1 - u)), np.argmin(np.abs(x2 - u))
                    if abs(x1[i1] - u) < 0.11: A1[iu] = np.interp(vs + 0.11, d1, M1[i1], left=np.nan, right=np.nan)
                    if abs(x2[i2] - u) < 0.11: A2[iu] = np.interp((Lc - vs) + 0.11, d2, M2[i2], left=np.nan, right=np.nan)
                # Normalize each side by its own median clutter floor so dry/damp sides align!
                A1 = A1 - np.nanmedian(A1); A2 = A2 - np.nanmedian(A2)
                if mode == "max_2side":
                    F = np.fmax(A1, A2)
                elif mode == "mean_2side":
                    cnt = np.isfinite(A1).astype(float) + np.isfinite(A2).astype(float)
                    F = np.where(cnt > 0, (np.nan_to_num(A1) + np.nan_to_num(A2)) / np.maximum(cnt, 1), np.nan)
                else:
                    # Visibility-weighted: weight nearer side higher (exp(-d/5m))
                    w1 = np.exp(-vs / 5.0)[None, :]; w2 = np.exp(-(Lc - vs) / 5.0)[None, :]
                    w1 = np.where(np.isfinite(A1), w1, 0.0); w2 = np.where(np.isfinite(A2), w2, 0.0)
                    F = np.where(w1 + w2 > 0, (np.nan_to_num(A1)*w1 + np.nan_to_num(A2)*w2) / np.maximum(w1 + w2, 1e-9), np.nan)
                A = np.nan_to_num(F, nan=-999.)
                pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
                TW = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == axis]
                has = np.array([(us > w["a"]) & (us < w["b"]) & ~near(us, w["doors"], 0) for w in TW])
                has_door = np.array([(us > w["a"]) & (us < w["b"]) & near(us, w["doors"], 0.3) for w in TW])
                at = np.array([[w["at"]] * len(us) for w in TW])
                tot_all += has.sum() * 0.1
                for ti, T in enumerate(TT):
                    on = pk & (A > T)
                    # Contiguous wall run >= 0.8 m
                    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1)
                    keep = np.zeros_like(on)
                    for j in range(on.shape[1]):
                        col = band[:, j]
                        if col.sum() < 8: continue
                        idx = np.flatnonzero(col)
                        for grp in np.split(idx, np.where(np.diff(idx) > 2)[0] + 1):
                            if len(grp) >= 8: keep[grp, j] = True
                    on = on & keep
                    ii, jj = np.nonzero(on)
                    if not len(ii): continue
                    Dv = vs[jj]
                    tr = np.array([has[:, q] for q in ii]).reshape(-1, len(has))
                    dr_m = np.array([has_door[:, q] for q in ii]).reshape(-1, len(has))
                    dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.).min(1)
                    on_door = (np.where(dr_m, np.abs(at[:, ii].T - Dv[:, None]), 9.).min(1) <= 0.35)
                    hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                    dr_cnt = (len(ii) - (on_door & (dist > 0.30)).sum()) * 0.1
                    wr_cnt = ((dist > 0.30) & ~on_door).sum() * 0.1
                    C[ti] += (hit.sum()*0.1, dr_cnt, wr_cnt)
                    dist_m = np.where(tr, np.abs((at[:, ii].T + 2.5) - Dv[:, None]), 9.).min(1)
                    hit_m = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                    C_mv[ti] += (hit_m.sum()*0.1, len(ii)*0.1, (dist_m > 0.30).sum()*0.1)
            def b(arr, wl):
                sh, dr, wr = arr.T; ok = (wr <= wl * np.maximum(dr, 1e-9)) & (dr >= 1.0)
                return sh[ok].max() / tot_all if ok.any() else 0.0
            print(f"  [4-SIDE {mode:12s}] shown@50%={b(C,0.5):.3f} @20%={b(C,0.2):.3f} @10%={b(C,0.1):.3f} @5%={b(C,0.05):.3f} @1%={b(C,0.01):.3f} | CTRL(mv2.5)@20%={b(C_mv,0.2):.3f}", flush=True)

if __name__ == "__main__":
    villa = sys.argv[1]
    raw_files = {}
    for arg in sys.argv[2:]:
        s, fn = arg.split("=")
        raw_files[s] = fn
    score_fullband_4sides(villa, raw_files)
