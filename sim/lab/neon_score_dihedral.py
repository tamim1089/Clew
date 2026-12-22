"""Exact 3D Floor-Wall Dihedral Focuser for High/Elevated Pitched-Down Drones (ZERO WALL CONTACT!).
Physics:
  When a drone flies above the garden wall / neighbour (z_drone = 3.8..8.5 m) and looks downward
  at pitch 30..55 deg, a vertical inner wall at depth D behind the outer wall reflects back to the
  drone via the 90-degree floor-wall dihedral (z_floor = 3.5 m upper floor, z_floor = 0.0 m ground floor)!
  Its exact 2-way path length is:
      L_dihedral(D, z_floor) = 2 * sqrt((a + D)^2 + (z_drone - z_floor)^2 + (dx/2)^2) + 2*d_wall_refract
  And because it is a 2-bounce (EVEN) reflection, it lights up PURELY in `odd_cp` (`VV - HH`) in Sionna,
  while 1-bounce flat roof/ground specular returns sit in `even_cp` (`VV + HH`)!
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

def focus_dihedral(npz_path, villa="G502", side="east", z_floor=3.5, pol_channel="odd_cp", add_noise=True, seed=42):
    os.environ["VILLA"] = villa; os.environ["SIDE"] = side
    import villa as V; importlib.reload(V)

    q = np.load(npz_path)
    tx = q["tx"].astype(np.float64); rx = q["rx"].astype(np.float64)
    freqs = q["freqs"].astype(np.float64); a_dist = float(q["dist"])
    nf = len(freqs); df = freqs[1] - freqs[0]
    Dp = V.OUT["depth"]
    L_side = 15.0 if side in ("back", "front") else Dp
    L_depth = Dp if side in ("back", "front") else 15.0

    H_vv = q["H_vv"].astype(np.complex128)
    H_hh = q["H_hh"].astype(np.complex128) if "H_hh" in q.files else H_vv
    H_vh = q["H_vh"].astype(np.complex128) if "H_vh" in q.files else np.zeros_like(H_vv)
    H_hv = q["H_hv"].astype(np.complex128) if "H_hv" in q.files else np.zeros_like(H_vv)

    if pol_channel == "VV": H = H_vv
    elif pol_channel == "HH": H = H_hh
    elif pol_channel == "odd_cp": H = 0.5 * ((H_vv - H_hh) + 1j * (H_vh + H_hv))   # 2-bounce EVEN dihedral in Sionna!
    elif pol_channel == "even_cp": H = 0.5 * ((H_vv + H_hh) + 1j * (H_vh - H_hv))  # 1-bounce ODD mirror in Sionna!
    else: raise ValueError(pol_channel)

    if add_noise:
        rng = np.random.default_rng(seed)
        P_INST, NF_DB, KT = 1e-6, 6.0, 1.380649e-23 * 290
        g_tx = 10 ** (1.5 if float(q["hpbw"]) < 40 else 0.8)
        H = H / np.sqrt(g_tx)
        span = max(np.ptp(0.5 * (tx[:, 0] + rx[:, 0])) + 0.4, 1.0)
        t_pair = (128 / 8 / 1.2) / (len(tx) / span); t_tone = t_pair / nf
        sigma = np.sqrt(KT * 10 ** (NF_DB / 10) / (t_tone * P_INST))
        H = H + (rng.standard_normal(H.shape) + 1j * rng.standard_normal(H.shape)) * sigma / np.sqrt(2)

    win = blackmanharris(nf); win /= win.mean()
    nfft = 1 << int(np.ceil(np.log2(nf * 8)))
    P = np.fft.ifft(H * win[None, :], n=nfft, axis=1); dL = C0 / (nfft * df)

    eps_out = V.HB_EPS * V.EPSF.get("out", 1.0); t_out = V.EXT_T
    eps_slab = 5.24; t_slab = V.SLAB_T
    x_edges = np.arange(0.05, L_side - 0.05 + 1e-9, 0.10)
    nx = len(x_edges) - 1; xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    ds = np.arange(0.50, L_depth - 0.55, DG)

    dx = rx[:, 0] - tx[:, 0]; xm = 0.5 * (tx[:, 0] + rx[:, 0])
    dz_fl = 0.5 * (tx[:, 2] + rx[:, 2]) - float(z_floor)
    xb = np.digitize(xm, x_edges) - 1; ok_x = (xb >= 0) & (xb < nx)

    M_pow = np.zeros((nx, len(ds)), dtype=np.float64)
    for j0 in range(0, len(ds), 40):
        Dj = ds[j0:j0 + 40]
        # Exact 2-way dihedral corner path length:
        # From (tx_x, -a, z_a) -> dihedral line (x, D, z_floor) -> (rx_x, -a, z_a)
        # Image of corner across floor+wall is at (x, +a + 2D, 2*z_floor - z_a)!
        # Path length = sqrt(dx^2 + (2*(a+D))^2 + (2*dz_fl)^2)
        y2 = 2.0 * (a_dist + Dj[None, :])
        z2 = 2.0 * dz_fl[:, None]
        L_air = np.sqrt(dx[:, None]**2 + y2**2 + z2**2)
        # Refraction delay: crosses either outer wall (if z_entry < 7.0) OR roof slab (if z_entry >= 7.0)!
        # Compute z where ray crosses y=0 (outer wall): z_hit = z_a - (a/(a+D)) * dz_fl
        z_hit = tx[:, 2:3] - (a_dist / (a_dist + Dj[None, :])) * dz_fl[:, None]
        cos_w = np.abs(y2) / (L_air + 1e-12)
        cos_s = np.abs(z2) / (L_air + 1e-12)
        extra_w = 2.0 * t_out * (np.sqrt(np.maximum(eps_out - (1.0 - cos_w**2), 0.1)) - cos_w)
        extra_s = 2.0 * t_slab * (np.sqrt(np.maximum(eps_slab - (1.0 - cos_s**2), 0.1)) - cos_s)
        extra = np.where(z_hit < 7.0, extra_w, extra_s)
        # If ground floor (z_floor < 1) and z_a > 3.5, ray also crosses the z=3.5 m first-floor slab!
        if z_floor < 1.0 and float(tx[0, 2]) > 3.5:
            extra = extra + np.where(z_hit > 3.5, extra_s, 0.0)
        L_tot = L_air + extra
        idx = L_tot / dL; i0 = np.clip(np.floor(idx).astype(int), 0, nfft - 2); w = idx - i0
        v = ((1 - w) * np.take_along_axis(P, i0, 1) + w * np.take_along_axis(P, i0 + 1, 1)) * np.exp(2j * np.pi * freqs[0] * L_tot / C0) * ((idx >= 0) & (idx < nfft - 1))
        acc = np.zeros((nx, len(Dj)), dtype=np.complex128); cnt = np.zeros(nx)
        np.add.at(acc, xb[ok_x], v[ok_x]); np.add.at(cnt, xb[ok_x], 1.0)
        acc = acc / np.maximum(cnt[:, None], 1.0)
        cs = np.cumsum(np.pad(acc, ((1, 0), (0, 0))), axis=0)
        box = (cs[5:] - cs[:-5]) / 5.0
        M_pow[2:nx-2, j0:j0 + len(Dj)] = np.abs(box)**2

    R_sl = np.sqrt((a_dist + ds)**2 + (float(tx[0, 2]) - z_floor)**2)
    M_db = 10.0 * np.log10(M_pow + 1e-30) + 20.0 * np.log10(R_sl)[None, :]
    M_med = np.stack([np.nanmedian(M_db[max(0, i-3):i+4], 0) for i in range(nx)])

    # Score against truth walls on floor z_floor!
    ax = "x" if side in ("back", "front") else "y"
    place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[side]
    near = lambda arr, U, m: np.any([(arr > u[0] - m) & (arr < u[1] + m) for u in U] + [np.zeros(len(arr), bool)], 0)
    FW = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] <= z_floor + 1.0 <= w["z"][1] and w.get("grp") == "in" and w["axis"] == ax]
    has = np.array([(xc > w["a"]) & (xc < w["b"]) & ~near(xc, w["doors"], 0) for w, p in FW])
    has_door = np.array([(xc > w["a"]) & (xc < w["b"]) & near(xc, w["doors"], 0.3) for w, p in FW])
    P_arr = np.array([p for w, p in FW])
    at = P_arr[:, None] * np.ones((1, len(xc)))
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
            hit = np.array([[(np.abs(Dv[ii == k] - at[n, k]) <= .25).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
            sh = hit.sum() * 0.1; dr = (len(ii) - (on_door & (dist > 0.35)).sum()) * 0.1
            wr = ((dist > 0.35) & ~on_door).sum() * 0.1
            if dr >= 0.5 and wr <= wl * dr and sh / tot > bsh:
                bsh = sh / tot
                hm = np.array([[(np.abs(Dv[ii == k] - (at[n, k] + 2.5)) <= .25).any() if has[n, k] and (ii == k).any() else False for k in range(has.shape[1])] for n in range(len(has))])
                bmv = hm.sum() * 0.1 / tot
        res[wl] = (round(bsh, 3), round(bmv, 3))
    print(f"  [DIHEDRAL {os.path.basename(npz_path):32s} | zfl={z_floor:.1f} | {pol_channel:7s}] "
          + " ".join(f"{int(k*100)}%:{v[0]:.3f}(mv:{v[1]:.2f})" for k, v in res.items())
          + f" | cmed={cmed:.1f} p90={cp90:.1f}", flush=True)
    return xc, ds, M_med, FW, has, at

if __name__ == "__main__":
    for fn in sys.argv[1:]:
        for zfl in (3.5, 0.0):
            for pol in ("odd_cp", "even_cp", "VV"):
                focus_dihedral(fn, "G502", "east", z_floor=zfl, pol_channel=pol)
