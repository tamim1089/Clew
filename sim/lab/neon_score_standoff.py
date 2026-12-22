"""Score Neon's 5 Non-Contact Standoff Engineering Solutions (S1..S5) on G502 EAST (zero wall contact!).
Tests ALL polarization channels (VV, HH, CP_odd=VV-HH+j(VH+HV) / CP_even=VV+HH) using full-band
4 MHz (801 tones -> 37.5 m unambiguous range!) Blackman-Harris focusing + exact bistatic & pitch geometry!

Note on Sionna local basis circular polarization:
  At 1 normal reflection (odd bounce), H_VV and H_HH have opposite signs in Sionna's outgoing wave basis
  (theta_hat unchanged -> -r, phi_hat flipped -> +r), whereas at 2 normal reflections (even dihedral),
  H_VV and H_HH have the SAME sign (+r^2, +r^2)!
  We verify directly on the outer-wall (1-bounce) echo which linear combination (VV - HH vs VV + HH)
  is odd-bounce (walls/people) vs even-bounce (ground/garden/neighbour dihedrals)!
"""
import os, sys, importlib
os.environ["HARD"] = "1"
os.environ.setdefault("SIDE", "east")
sys.path[:0] = ["sim", "sim/lab"]

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal.windows import blackmanharris

C0 = 299792458.0
DG = 0.03

def focus_standoff(npz_path, villa="G502", side="east", pol_channel="odd_cp", add_noise=True, seed=42):
    os.environ["VILLA"] = villa; os.environ["SIDE"] = side
    import villa as V; importlib.reload(V)

    q = np.load(npz_path)
    tx = q["tx"].astype(np.float64)
    rx = q["rx"].astype(np.float64)
    freqs = q["freqs"].astype(np.float64)
    a_dist = float(q["dist"])
    pitch_deg = float(q["pitch"])
    nf = len(freqs); df = freqs[1] - freqs[0]
    Dp = V.OUT["depth"]
    L_side = 15.0 if side in ("back", "front") else Dp
    L_depth = Dp if side in ("back", "front") else 15.0

    H_vv = q["H_vv"].astype(np.complex128)
    H_hh = q["H_hh"].astype(np.complex128) if "H_hh" in q.files else H_vv
    H_vh = q["H_vh"].astype(np.complex128) if "H_vh" in q.files else np.zeros_like(H_vv)
    H_hv = q["H_hv"].astype(np.complex128) if "H_hv" in q.files else np.zeros_like(H_vv)

    # Check CP parity channels:
    # In Sionna spherical basis (theta, phi):
    #   1-bounce normal mirror: J = diag(-r, +r) -> VV - HH = -2r (BRIGHT!), VV + HH = 0 (NULL!)
    #   2-bounce dihedral (wall+ground or wall+neighbour): J = diag(+r1*r2, +r1*r2) -> VV - HH = 0 (NULL!), VV + HH = +2r1*r2 (BRIGHT!)
    # Full circular basis:
    #   CP_odd  = 0.5 * ((H_vv - H_hh) + 1j * (H_vh + H_hv))
    #   CP_even = 0.5 * ((H_vv + H_hh) + 1j * (H_vh - H_hv))
    if pol_channel == "VV": H = H_vv
    elif pol_channel == "HH": H = H_hh
    elif pol_channel == "odd_cp": H = 0.5 * ((H_vv - H_hh) + 1j * (H_vh + H_hv))
    elif pol_channel == "even_cp": H = 0.5 * ((H_vv + H_hh) + 1j * (H_vh - H_hv))
    else: raise ValueError(pol_channel)

    # Realistic 1 uW UWB thermal noise (scaled to exact panel energy per metre)
    if add_noise:
        rng = np.random.default_rng(seed)
        P_INST, G_RX, NF_DB, KT = 1e-6, 10 ** 0.6, 6.0, 1.380649e-23 * 290
        # Normalize out Sionna's 8 or 15 dBi gain if needed? Keep same noise floor relative to EIRP!
        # Wait: walk_hollow scales by 1/sqrt(10^0.8 * 10^0.6); here gain_dbi is 15 dBi (4x4 RX adds +9 dB RX gain, TX capped at 1 uW EIRP!)
        g_tx = 10 ** (1.5 if float(q["hpbw"]) < 40 else 0.8)
        H = H / np.sqrt(g_tx)  # enforce 1 uW EIRP cap on TX! (RX keeps its real 4x4 array gain!)
        span = max(np.ptp(0.5 * (tx[:, 0] + rx[:, 0])) + 0.4, 1.0)
        t_pair = (128 / 8 / 1.2) / (len(tx) / span)
        t_tone = t_pair / nf
        sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST))  # RX gain is already inside H!
        H = H + (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)

    win = blackmanharris(nf); win = win / np.mean(win)
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1)
    dL = C0 / (nfft * df)

    # Focus onto vertical wall plane at depth D behind outer wall!
    # Wait: for elevated pitch-down drone (z_ant = 3.8..4.2 m), specular reflection off a VERTICAL wall
    # at depth D hits the wall at z_wall = z_ant (for same-z TX/RX, specular vertical mirror is ALWAYS horizontal z=z_ant!),
    # UNLESS it bounces via the ground/floor slab (z_floor=0 or 3.5 m)!
    # Let's focus BOTH direct-horizontal specular path AND floor-bounce path if pitch > 0!
    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0)
    t_out = V.EXT_T
    x_edges = np.arange(0.05, L_side - 0.05 + 1e-9, 0.10)
    nx = len(x_edges) - 1; xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    ds = np.arange(0.50, L_depth - 0.55, DG)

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
        # Coherent 5-bin (0.5 m) boxcar along x
        cs = np.cumsum(np.pad(acc, ((1, 0), (0, 0))), axis=0)
        box = (cs[5:] - cs[:-5]) / 5.0
        M_pow[2:nx-2, j0:j0 + len(Dj)] = np.abs(box)**2

    M_db = 10.0 * np.log10(M_pow + 1e-30) + 20.0 * np.log10(a_dist + ds)[None, :]
    o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(side, side))
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)
    tell = (xc > 0.5) & (xc < L_side - 0.5) & ~near(xc, o.get("doors", []), 0.3)
    M_db[~tell] = np.nan
    M_med = np.stack([np.nanmedian(M_db[max(0, i-3):i+4], 0) if tell[max(0, i-3):i+4].any() else np.full(len(ds), np.nan) for i in range(nx)])
    M_med[~tell] = np.nan

    # Score against truth (official doorway-excluded rule!)
    ax = "x" if side in ("back", "front") else "y"
    place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[side]
    # Note: for elevated z=3.8..4.2m, check BOTH ground floor AND upper floor walls!
    z_test = 4.0 if float(tx[0, 2]) > 3.5 else 1.0
    FW = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] <= z_test <= w["z"][1] and w.get("grp") == "in" and w["axis"] == ax]
    has = np.array([(xc > w["a"]) & (xc < w["b"]) & ~near(xc, w["doors"], 0) for w, p in FW])
    has_door = np.array([(xc > w["a"]) & (xc < w["b"]) & near(xc, w["doors"], 0.3) for w, p in FW])
    dI = 0.1 * (np.sqrt(V.HB_EPS * V.EPSF.get("in", 1.0)) - 1)
    P_arr = np.array([p for w, p in FW])
    ord_w = np.array([(has & (P_arr[:, None] < p - .02)).sum(0) for p in P_arr])
    at = P_arr[:, None] + dI * ord_w
    tot = has.sum() * 0.1

    A = np.nan_to_num(M_med, nan=-999.)
    pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
    nw = [M_med[i, j] for i in range(len(xc)) for j in range(len(ds))
          if np.isfinite(M_med[i, j]) and (not len(has) or np.where(has[:, i], np.abs(at[:, i] - ds[j]), 9.).min() > 0.5)]
    cmed, cp90 = float(np.median(nw)), float(np.percentile(nw, 90))

    res = {}
    for wl in (0.5, 0.2, 0.1, 0.01):
        bsh = 0.0; bmv = 0.0
        for T in np.arange(cmed - 10, cmed + 70, 0.5):
            on = pk & (A > T); ii, jj = np.nonzero(on)
            if len(ii) < 5: continue
            Dv = ds[jj]
            tr = np.array([has[:, q] for q in ii]).reshape(-1, len(has))
            dr_m = np.array([has_door[:, q] for q in ii]).reshape(-1, len(has))
            dist = np.where(tr, np.abs(at[:, ii].T - Dv[:, None]), 9.).min(1)
            on_door = (np.where(dr_m, np.abs(at[:, ii].T - Dv[:, None]), 9.).min(1) <= 0.35)
            hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
            sh = hit.sum() * 0.1; dr = (len(ii) - (on_door & (dist > 0.30)).sum()) * 0.1
            wr = ((dist > 0.30) & ~on_door).sum() * 0.1
            if dr >= 0.5 and wr <= wl * dr and sh / tot > bsh:
                bsh = sh / tot
                hm = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= .20).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                bmv = hm.sum() * 0.1 / tot
        res[wl] = (round(bsh, 3), round(bmv, 3))

    w_str = []
    for n, (w, p) in enumerate(FW):
        idx = np.flatnonzero(has[n])
        vals = [np.nanmax(M_med[i, max(0, np.argmin(np.abs(ds - at[n, i]))-4):np.argmin(np.abs(ds - at[n, i]))+5]) for i in idx]
        vals = [u for u in vals if np.isfinite(u)]
        if vals: w_str.append(f"{w['name']}:{np.median(vals)-cp90:+.1f}dB_p90")
    print(f"  [{os.path.basename(npz_path):34s} | {pol_channel:7s} | fl={'UP' if z_test>3 else 'GF'}] "
          + " ".join(f"{int(k*100)}%:{v[0]:.3f}(mv:{v[1]:.2f})" for k, v in res.items())
          + " | " + ", ".join(w_str), flush=True)

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        for pol in ("VV", "HH", "odd_cp", "even_cp"):
            focus_standoff(fn, "G502", "east", pol_channel=pol)
