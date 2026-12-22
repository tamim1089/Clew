"""A10 step 3: estimate the outer walls' delay d = t (sqrt(eps) - 1) from the radar's own echoes, then score M1.

1. Ripple check (why the spectral ripple cannot be used). Sionna RT 2.2.1 does put a ripple in the slab reflection
   (rt/utils/electromagnetics.py line 87 q = 2 pi d / lambda sqrt(eta - sin^2 theta); line 106 r = r'(1 - exp(-j2q)) /
   (1 - r'^2 exp(-j2q))). But sim/walk.py evaluates it once, at the scene frequency (line 229 sc.frequency = FC, 3.2 GHz) and
   builds H(f) with a pure phase ramp (line 266). So the data have no ripple. The check below measures the ripple of the
   gated facade-free boundary echo over 2.0 to 4.4 GHz and compares it with what the lossy slab formula would give.
   Also every pair lies within 0.6 m of the panel, so theta is under 6 degrees: the angle cannot separate t and eps anyway.
2. What the data do carry: walk.py adds the slab delay t (sqrt(eps - sin^2) - cos) to a path for every wall it crosses.
   A facade echo from the chest passes (1.1, 1.5 m) crosses the 2.5 m boundary wall twice, so its path is 2 Y + 2 d.
   The same echo from the raised pass (4.6 m) goes over the boundary wall: path 2 Y. Same facade block, same walk y:
   d = (L_chest - L_raised) / 2. No wall position, t or eps is read from the model.
   Rule fixed before comparing with the truth: facade block-only x ranges (0.4-1.1, 5.0-7.0, 8.6-10.3, 13.7-14.6 m),
   pairs with Tx-Rx separation < 0.1 m, range profile (Hann, zero padded x16) peak with a 3-point parabola, median over
   pairs, then d = (mean of the 1.1 and 1.5 m medians - the 4.6 m median) / 2. The facade is assumed to be the same
   material as the boundary wall (prior, same hollow block); t and eps are not separable, so t is fixed and
   eps = (1 + d / t)^2 on the ridge.
3. M1 (A_bnd, same code as inverse_crime.py) is scored with the estimated wall on three points of the ridge.
All numbers simulated. Usage: OMP_NUM_THREADS=1 taskset -c 3 nice -n 19 .venv/bin/python sim/lab/wall_delay_est.py
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inverse_crime as IC
O = IC.O
C = 299792458.0
BLOCK_X = ((0.4, 1.1), (5.0, 7.0), (8.6, 10.3), (13.7, 14.6))


def echo_path(H, f, lo, hi, nfft=16384):
    nf = len(f); dL = C / (nfft * (f[1] - f[0])); L = np.arange(nfft) * dL
    P = np.abs(np.fft.ifft(H * np.hanning(nf)[None, :], n=nfft, axis=1)); k = np.where((L > lo) & (L < hi))[0]; out = []
    for p in P:
        j = k[np.argmax(p[k])]; a, b, c = p[j - 1], p[j], p[j + 1]
        out.append((j + 0.5 * (a - c) / (a - 2 * b + c)) * dL)
    return np.array(out)


def ripple_check(H, tx, rx, f):
    """Relative rms ripple (cubic removed) of the mean gated boundary echo, 2.0 to 4.4 GHz, against the lossy slab model."""
    nf = len(f); nfft = 8192; w = np.hanning(nf)
    s = np.linalg.norm(tx - rx, axis=1); x = 0.5 * (tx[:, 0] + rx[:, 0])
    m = (s < 0.1) & (np.abs(tx[:, 2] - 1.1) < 0.05) & (x > 0) & (x < 15)
    P = np.fft.ifft(H[m] * w[None, :], n=nfft, axis=1); L = np.arange(nfft) * C / (nfft * (f[1] - f[0]))
    Hg = np.fft.fft(P * ((L > 1.5) & (L < 3.6))[None, :], axis=1)[:, :nf] / np.maximum(w, 1e-9)
    k = (f >= 2.0e9) & (f <= 4.4e9); ff = f[k]; A = np.abs(Hg).mean(0)[k]
    B = np.stack([((ff - ff.mean()) / 1e9) ** i for i in range(4)], 1)
    rip = lambda y: float(100 * np.std(y / (B @ np.linalg.lstsq(B, y, rcond=None)[0]) - 1))
    import villa as V                                       # model values, used only to show what a ripple would look like
    eta = 3.5 - 1j * V.hb_sigma(ff) / (2 * np.pi * ff * 8.8541878128e-12); n = np.sqrt(eta); rp = (1 - n) / (1 + n)
    e2 = np.exp(-2j * 2 * np.pi * 0.2 * n * ff / C)
    return {"data_ripple_rms_pct": rip(A), "lossy_slab_model_ripple_rms_pct": rip(np.abs(rp * (1 - e2) / (1 - rp ** 2 * e2)))}


if __name__ == "__main__":
    d = np.load(os.path.join(O.DATA, "walk_A_bnd_house.npz"))
    H, tx, rx, f = d["H"], d["tx"].astype(float), d["rx"].astype(float), d["freqs"]
    s = np.linalg.norm(tx - rx, axis=1); x = 0.5 * (tx[:, 0] + rx[:, 0])
    blk = sum(((x > a) & (x < b)) for a, b in BLOCK_X) > 0
    med = {}
    for z in (1.1, 1.5, 4.6):
        m = (s < 0.1) & (np.abs(tx[:, 2] - z) < 0.05) & (np.abs(rx[:, 2] - z) < 0.05) & blk
        med[z] = float(np.median(echo_path(H[m], f, 5.7, 6.9)))
    d_est = 0.5 * (0.5 * (med[1.1] + med[1.5]) - med[4.6])
    truth = 0.2 * (3.5 ** 0.5 - 1)
    out = {"status": "simulated", "ripple_check": ripple_check(H, tx, rx, f), "facade_echo_path_median_m": med,
           "d_est_m": d_est, "d_truth_m": truth, "d_error_mm": 1e3 * (d_est - truth),
           "note": "t and eps are not separable from d; facade assumed the same material as the boundary wall", "m1": {}}
    print(json.dumps({k: v for k, v in out.items() if k != "m1"}), flush=True)
    for name, dt, ke in (("baseline (model values)", 0, 1.0),):
        pass
    for t in (0.14, 0.20, 0.26):
        eps = (1 + d_est / t) ** 2
        IC.O.walls_known = lambda case, t=t, eps=eps: [(w[0], t, eps) + tuple(w[3:]) for w in IC._orig(case)]
        s_, _ = IC.run_m1(IC.CASE)
        out["m1"][f"t={t} eps={eps:.3f}"] = s_
        print(t, round(eps, 3), s_["found_facing"], s_["found"], s_["ghost"], s_["wall_err_m"], s_["per_wall_found"], flush=True)
    IC.O.walls_known = IC._orig
    b, _ = IC.run_m1(IC.CASE); out["m1"]["baseline"] = b
    for k, v in out["m1"].items():
        v["rel_change_vs_baseline"] = {q: round(abs(v[q] - b[q]) / b[q], 3) for q in ("found_facing", "found", "ghost")}
    json.dump(out, open(os.path.join(O.RES, "wall_delay_est_A.json"), "w"), indent=1)
