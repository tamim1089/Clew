# COPY for houses of any width, written by sim/wide/build.py from sim/lab/scan_small.py, md5 f329f77895ee4bd4814ce6a46b381467. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""Small home copy of a raw scan: the echo of a wall parallel to the side, for every place along the walk, every depth, every pair of antenna heights and four parts of the band. Simulated scans in, complex numbers out.
Every 0.1 m along the walk; each place adds the pairs within 0.1 m (triangle weight) with the exact delay of each antenna pair. wide() gives the older form: every 0.2 m, pairs within 0.3 m, less noise, blurs edges by about 0.3 m. Files with 0.2 m between places are already wide. Depth counts from the outer wall's face, without the extra delay inside the walls (a wall behind the 20 cm outer wall reads about 0.14 m too deep).
Usage: VILLA=G501 HARD=1 python sim/lab/scan_small.py <scan name, such as back, westlow, boom> ...   ->  results/oneside/around/profile/<villa>_<scan>.npz
Fields: S (height pair, place, depth, band part) complex64; n (height pair, place) = summed weight of the pairs behind each place, uneven because senders stand 0.4 m apart: divide S by n before comparing levels of single places; x, d, z (heights of sender and receiver), f (edges of the band parts in GHz), dist, rays."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
import numpy as np, villa as V
C0 = 299792458.0; villa = os.environ["VILLA"].split("_")[0]; EDGES = np.array([1.6, 2.4, 3.2, 4.0, 4.8]) * 1e9

def profile(H, tx, rx, F, dist, L, depth):
    """Sum of the pairs around each place, focused on a plane at each depth."""
    x = np.round(np.arange(-.1, L + .15, .1), 2); d = np.arange(-.3, depth, .03); m = (tx[:, 0] + rx[:, 0]) / 2; zz = np.round(np.c_[np.minimum(tx[:, 2], rx[:, 2]), np.maximum(tx[:, 2], rx[:, 2])], 2); Z = np.unique(zz, axis=0); off = np.round(np.hypot(tx[:, 0] - rx[:, 0], tx[:, 2] - rx[:, 2]), 3)
    W = np.array([np.where((F >= a) & (F < b + 1), 1., 0.) * 1. for a, b in zip(EDGES[:-1], EDGES[1:])]);
    for w in W: k = np.flatnonzero(w); w[k] = np.hanning(len(k) + 2)[1:-1]
    S = np.zeros((len(Z), len(x), len(d), len(W)), np.complex64); kern = {o: np.exp(2j * np.pi * np.outer(np.sqrt(o ** 2 + 4 * (d + dist) ** 2), F) / C0) for o in np.unique(off)}
    for iz, z in enumerate(Z):
        for o, E in kern.items():
            s = (zz == z).all(1) & (off == o)
            if not s.any(): continue
            w = np.clip(1 - np.abs(m[s][None] - x[:, None]) / .1, 0, None); g = w @ H[s]                  # place x tone
            for b, wb in enumerate(W): S[iz, :, :, b] += ((g * wb) @ E.T).astype(np.complex64)
    return x, d, Z, S

def wide(S, x):
    """The older form from the fine one. Exact, because a triangle of 0.3 m is a sum of triangles of 0.1 m."""
    if x[1] - x[0] > .15: return S, x
    i = np.arange(2, len(x) - 2, 2); return sum(c * S[:, i + k] for k, c in zip(range(-2, 3), (1 / 3, 2 / 3, 1, 2 / 3, 1 / 3))), x[i]

def selftest():
    F = np.linspace(1.6e9, 4.8e9, 401); t = np.array([(a, -2., 2.) for a in np.arange(0, 6, .05)]); r = t + [.025, 0, .3]; H = sum(g * np.exp(-2j * np.pi * F * np.sqrt((t[:, :1] - r[:, :1]) ** 2 + (t[:, 2:] - r[:, 2:]) ** 2 + 4 * (2 + D_) ** 2) / C0) for D_, g in ((0., 1.), (3., .1)))
    x, d, Z, S = profile(H, t, r, F, 2., 6., 5.); S, x = wide(S, x); p = 20 * np.log10(np.abs(S[0, 15]).sum(1)); a = p[np.abs(d) < .1].max(); k = np.abs(d - 3) < .3; assert abs(d[k][p[k].argmax()] - 3) < .04 and abs(p[k].max() - a + 20) < 1, (d[k][p[k].argmax()], p[k].max() - a); print("selftest ok")

if __name__ == "__main__":
    if sys.argv[1] == "selftest": selftest(); sys.exit()
    out = os.path.join(ROOT, "results/oneside/around/profile_wide"); os.makedirs(out, exist_ok=True)
    for n in sys.argv[1:]:
        q = np.load(os.path.join(ROOT, "data/oneside/wide", f"walk_A_bnd_h_{n}_v{villa}.npz")); side = next((s for s in ("west", "east", "back", "front") if n.startswith(s)), "front"); H = q["H"]; H = H.reshape(len(q["tx"]), -1, H.shape[-1])[:, 0]; dist = float(q["dist"]) if "dist" in q else -float(q["tx"][0, 1])
        L, dp = (V.OUT["width"], V.OUT["depth"]) if side in ("back", "front") else (V.OUT["depth"], V.OUT["width"]); tx, rx = q["tx"], q["rx"]; x, d, Z, S = profile(H, tx, rx, q["freqs"], dist, L, dp); zz = np.round(np.c_[np.minimum(tx[:, 2], rx[:, 2]), np.maximum(tx[:, 2], rx[:, 2])], 2); hat = np.clip(1 - np.abs((tx[:, 0] + rx[:, 0])[None] / 2 - x[:, None]) / .1, 0, None); N = np.array([hat[:, (zz == z).all(1)].sum(1) for z in Z], np.float32); f = os.path.join(out, f"{villa}_{n}.npz"); np.savez_compressed(f, S=S, n=N, x=x, d=d, z=Z, f=EDGES / 1e9, dist=dist, rays=q["rays"], ray_share=q["ray_share"], seams=q["seams"], **{k: q[k] for k in ("paths_wanted", "spec_table", "tx_per_trace", "s_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "hollow_rims", "short_bounces") if k in q}); print(f, S.shape, "pair weight per place, least / middle / most:", *(round(float(v), 1) for v in (N[:, 2:-2].min(), np.median(N), N.max())), f"{os.path.getsize(f) / 1e6:.1f} MB", flush=True)
        if "H_hollow" in q:                                       # the same rays with hollow blocks by frequency (sim/hollow.py), own folder so that nobody takes it for a scan; the farm on Colab moves only the file above
            o2 = "/content/out/results/oneside/around/profile_wide_hollow" if os.path.isdir("/content/out") else out + "_hollow"; os.makedirs(o2, exist_ok=True); h = q["H_hollow"]; h = h.reshape(len(tx), -1, h.shape[-1])[:, 0]; x, d, Z, S = profile(h, tx, rx, q["freqs"], dist, L, dp); f = os.path.join(o2, f"{villa}_{n}.npz")
            tmp = os.path.join(out, f"tmp_hollow_{villa}_{n}.npz"); np.savez_compressed(tmp, S=S, n=N, x=x, d=d, z=Z, f=EDGES / 1e9, dist=dist, rays=q["rays"], ray_share=q["ray_share"], seams=q["seams"], hollow=q["hollow"], **{k: q[k] for k in ("paths_wanted", "spec_table", "tx_per_trace", "s_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "hollow_rims", "short_bounces") if k in q}); os.replace(tmp, f); print(f, "hollow copy", flush=True)
