"""The two slow loops of walk.run_window (drop_copies and tone_sum, pair by pair) done for a whole window at once. Same answer up to rounding.
Selftest on made-up paths: python sim/fast_sum.py"""
import numpy as np


LAGS = 5 * int(__import__("os").environ.get("UNION", "1")) + 1      # neighbours in delay to compare with; the same path comes once per turn (UNION in walk_hollow.py)


def keep_first(pair, tau, inter, objects, verts, c0=299792458.0):
    """drop_copies for all pairs together. pair, tau (path,), inter and objects (depth, path), verts (depth, path, 3); pair is sorted. Returns the kept path numbers, in order."""
    o = np.lexsort((np.arange(len(tau)), tau, pair)); p, t = pair[o], tau[o]; keep = np.ones(len(o), bool)
    for lag in range(1, LAGS):
        if len(o) <= lag: break
        q = np.flatnonzero((p[lag:] == p[:-lag]) & (np.abs(t[lag:] - t[:-lag]) * c0 < 1e-4))       # only these few need the slow comparison
        if not len(q): continue
        a, b = o[q], o[q + lag]; ia = inter[:, a]; off = ia == 0
        same = (ia == inter[:, b]).all(0) & ((objects[:, a] == objects[:, b]) | off).all(0) & ((np.abs(verts[:, a] - verts[:, b]).max(-1) < 5e-3) | off).all(0)
        keep[q[same] + lag] = False
    return np.sort(o[keep])


def drop_repeats(tau, valid, inter, verts, objects, prims, c0=299792458.0):
    """The same window traced several times and joined: switches off every path that was there before. tau, valid (rx, tx, path); inter, objects, prims (depth, rx, tx, path); verts (..., 3).
    Same path: same pair, kinds and surfaces in order (at an edge, inter 8, also the same face: two rims of a box corner are two paths), length within 0.1 mm, every point within 5 mm."""
    i, j, k = np.nonzero(valid); at = (i, j, k)
    if not len(i): return valid
    h = (i * valid.shape[1] + j).astype(np.uint64); M = np.uint64(0x9E3779B97F4A7C15)
    for d in range(len(inter)):
        n = inter[d][at].astype(np.int64); on = n != 0; c = np.where(on, n + 16 * (objects[d][at].astype(np.int64) + 2) + (1 << 24) * np.where(n == 8, prims[d][at].astype(np.int64) // 2 + 1, 0), 0)
        h = (h ^ (h >> np.uint64(29))) * M + c.astype(np.uint64)
    L = tau[at].astype(float) * c0; o = np.lexsort((L, h)); h, L = h[o], L[o]; i, j, k = i[o], j[o], k[o]; drop = np.zeros(len(o), bool)
    for lag in range(1, len(o)):
        q = np.flatnonzero((h[lag:] == h[:-lag]) & (L[lag:] - L[:-lag] < 1e-4))
        if not len(q): break
        x, y = q, q + lag; off = inter[:, i[x], j[x], k[x]] == 0
        drop[y[((np.abs(verts[:, i[x], j[x], k[x]] - verts[:, i[y], j[y], k[y]]).max(-1) < 5e-3) | off).all(0)]] = True
    valid = valid.copy(); valid[i[drop], j[drop], k[drop]] = False; return valid


def tone_sums(pair, a, t, freqs, fc, block=20):
    """Sum of paths at every tone, per pair: a (path, pol), t (path,) real or complex. Returns (pair numbers, sums (pair, pol, tone)). Phases come from repeated multiplication, re-anchored every block."""
    nf = len(freqs); df = freqs[1] - freqs[0]; t = t.astype(np.complex128 if np.iscomplexobj(t) else np.float64); nb = -(-nf // block)
    z = np.exp(-2j * np.pi * df * t); fi = np.empty((len(t), block), np.complex128); fi[:, 0] = 1
    for k in range(1, block): fi[:, k] = fi[:, k - 1] * z
    zb = np.exp(-2j * np.pi * df * block * t); co = np.empty((len(t), nb), np.complex128); co[:, 0] = np.exp(-2j * np.pi * (freqs[0] - fc) * t)
    for k in range(1, nb): co[:, k] = co[:, k - 1] * zb
    u, s = np.unique(pair, return_index=True); e = np.r_[s[1:], len(pair)]; out = np.empty((len(u), a.shape[1], nf), np.complex128)
    for n, (i, j) in enumerate(zip(s, e)):
        for q in range(a.shape[1]): out[n, q] = ((a[i:j, q, None] * co[i:j]).T @ fi[i:j]).reshape(-1)[:nf]
    return u, out


if __name__ == "__main__":
    import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("VILLA", "G42"); import walk as K
    r = np.random.default_rng(1); P = 60; n = r.integers(1, 1500, P); pair = np.repeat(np.arange(P) * 3, n); M = len(pair); D = 8
    tau = r.uniform(1e-8, 2e-7, M); inter = r.integers(0, 5, (D, M)); obj = r.integers(0, 40, (D, M)); v = r.uniform(0, 15, (D, M, 3)).astype(np.float32)
    for _ in range(4):                                                    # copies of a neighbour, some exact, some 3 mm or 8 mm off, some with another surface
        i = r.integers(1, M, M // 6); i = i[pair[i] == pair[i - 1]]; tau[i] = tau[i - 1] + r.choice([0, 2e-13, 5e-13], len(i)); inter[:, i] = inter[:, i - 1]; obj[:, i] = obj[:, i - 1]; v[:, i] = v[:, i - 1] + r.choice([0, .003, .008], len(i))[None, :, None].astype(np.float32); w = i[::5]; obj[0, w] += 1
    a = (r.normal(size=(M, 1)) + 1j * r.normal(size=(M, 1))).astype(np.complex64); t2 = tau + 1e-9 - 1j * 1e-11 * r.uniform(size=M)
    t0 = time.time(); old = [k0 + K.drop_copies(tau[k0:k1], inter[:, k0:k1], obj[:, k0:k1], v[:, k0:k1]) for k0, k1 in zip(np.r_[0, np.cumsum(n)[:-1]], np.cumsum(n))]; H0 = np.array([K.tone_sum(a[k].T, t2[k]) for k in old]); t1 = time.time()
    k = keep_first(pair, tau, inter, obj, v); u, H1 = tone_sums(pair[k], a[k], t2[k], K.FREQS, K.FC); t3 = time.time()
    assert np.array_equal(np.concatenate(old), k), "other paths kept"; err = np.abs(H1 - H0).max() / np.abs(H0).max(); assert err < 1e-10, err
    print(f"fast_sum selftest ok: {M} paths, {M - len(k)} copies dropped, largest difference {err:.1e}, old {t1 - t0:.2f} s, new {t3 - t1:.2f} s")
