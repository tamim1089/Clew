"""Put effects into a clean simulated scan that a real radar meets and our ray tracer leaves out. Simulated. Levels are assumptions unless a source is named.
  clutter  many small scatterers all over the house, with 10 % of the energy of the echoes from inside. Source for the size: a measured street had 16 to 21 % of its energy in late
           echoes, the ray-traced one 0 to 11 % (arXiv 2611.05128)
  house    the same clutter, but at fixed places in the house, so every side meets the same scatterers (clutter draws new places for every side, which is wrong for a real house)
  bands    no transmission where phones, Wi-Fi and satellite navigation work (list below, assumption for the UAE): those tones are zero
  chan     every antenna pair keeps a gain and phase error over frequency after calibration: 0.5 dB and 4 degrees rms, 100 MHz wide (assumption)
  floor    receiver floor that follows the strongest signal (phase noise, converter): noise 70 dB under the total power of each pair, per tone (assumption)
  heat     the receiver's heat noise as in oneside.py, added here so that a repair has to work on noisy data
  fill     the repair: missing tones rebuilt from the good ones (fill.py)
Usage: python stress.py <raw npz> <out npz> clutter,bands,chan,floor"""
import sys, zlib, numpy as np
C0 = 299792458.0; BANDS = [(1.559, 1.610), (1.805, 1.880), (2.110, 2.170), (2.400, 2.4835), (2.500, 2.690), (3.300, 3.800)]
z = dict(np.load(sys.argv[1], allow_pickle=True)); H = z["H"].astype(np.complex64); f = z["freqs"].astype(float); tx, rx = z["tx"].astype(float), z["rx"].astype(float); W = sys.argv[3].split(",")
g = np.random.default_rng(zlib.crc32(sys.argv[1].split("walk_")[-1].encode())); df = f[1] - f[0]; nf = len(f); p0 = np.mean(abs(H) ** 2)
if "clutter" in W or "house" in W:
    P = np.mean(abs(np.fft.ifft(H * np.hanning(nf), axis=1)) ** 2, 0); r = np.arange(nf) * C0 / (nf * df) / 2                     # mean power against one-way distance
    K = 1200; s = np.c_[g.uniform(tx[:, 0].min(), tx[:, 0].max(), K), g.uniform(0.5, 13.0, K), g.uniform(0.05, 3.0, K)]           # wall face is at y = 0, the walk at y = -1.8
    v0 = np.ones(K)
    if "house" in W:
        import re; sys.path[:0] = ["sim", "sim/lab"]; import around as A; m = re.search(r"_h_\w*?(west|east|back|front|boom|pole)\w*_v(G\d+)", sys.argv[1]); h = np.random.default_rng(zlib.crc32(m[2].encode())); q = np.c_[h.uniform(0, A.W, K), h.uniform(0, A.DEPTH, K), h.uniform(0.05, 3.0, K)]
        s = np.column_stack([*{"west": (q[:, 1], q[:, 0]), "east": (q[:, 1], A.W - q[:, 0]), "back": (q[:, 0], A.DEPTH - q[:, 1]), "front": (q[:, 0], q[:, 1]), "boom": (q[:, 0], q[:, 1]), "pole": (q[:, 0], q[:, 1])}[m[1]], q[:, 2]]); v0 = h.rayleigh(1, K)
    a = np.sqrt(np.interp(s[:, 1] + abs(tx[:, 1].mean()), r, P)) * (v0 if "house" in W else g.rayleigh(1, K)) * np.exp(2j * np.pi * g.random(K)); c = np.zeros_like(H)
    near = 5.0                                                                                                                     # each scatterer is seen from up to 5 m along the walk
    for i in range(len(H)):
        k = abs(s[:, 0] - tx[i, 0]) < near; d = np.linalg.norm(s[k] - tx[i], axis=1) + np.linalg.norm(s[k] - rx[i], axis=1)
        c[i] = (np.exp(-2j * np.pi / C0 * d[:, None] * f[None]) * a[k, None]).sum(0)
    q = np.fft.ifft(H, axis=1); q[:, r < abs(tx[:, 1].mean()) + 0.5] = 0; q[:, r > 16] = 0; inside = np.mean(abs(np.fft.fft(q, axis=1)) ** 2)
    import os; lev = float(os.environ.get("CLUTTER", 0.10)); c *= np.sqrt(lev * inside / np.mean(abs(c) ** 2)); H = H + c; print("inside echoes %.1f dB under the total; clutter %.1f dB under the inside echoes" % (10 * np.log10(p0 / inside), -10 * np.log10(lev)))
if "chan" in W:
    key = np.round(np.c_[tx[:, 2], rx[:, 2], rx[:, 0] - tx[:, 0]], 2); _, u = np.unique(key, axis=0, return_inverse=True); u = u.ravel(); n = u.max() + 1; m = max(2, int(nf * df / 100e6)); xk = np.linspace(0, nf - 1, m)
    e = np.array([np.interp(np.arange(nf), xk, g.standard_normal(m)) * 0.5 / 8.686 + 1j * np.interp(np.arange(nf), xk, g.standard_normal(m)) * np.radians(4) for _ in range(n)]); H = H * np.exp(e[u]); print(n, "antenna pairs with their own error")
if "floor" in W:
    s0 = np.sqrt(np.mean(abs(H) ** 2, 1, keepdims=True) * 10 ** -7.0); H = H + s0 * (g.standard_normal(H.shape) + 1j * g.standard_normal(H.shape)) / np.sqrt(2)
if "heat" in W:                                                                                                                       # the receiver's own heat noise, put in before any repair (the image step adds its own once more)
    sys.path.insert(0, "sim"); import oneside as O
    for h in np.unique(tx[:, 2]): m = tx[:, 2] == h; H[m] = O.add_noise(H[m], f, O.t_eq(tx, m), g)[0]
if "bands" in W:
    k = np.any([(f >= a * 1e9) & (f <= b * 1e9) for a, b in BANDS], 0); H[:, k] = 0; print("tones switched off: %d of %d" % (k.sum(), nf))
if "fill" in W:
    import os; sys.path[:0] = ["sim", os.path.dirname(os.path.abspath(__file__))]; import fill as R; H = R.fill(H, f); print("missing tones rebuilt from the good ones")
z["H"] = H.astype(np.complex64); np.savez(sys.argv[2], **z)
