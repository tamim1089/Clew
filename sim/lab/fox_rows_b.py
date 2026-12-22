"""Fox: test rows on the 1 m, rows 2.0/2.3 scans of G502. Argument: wall (far wall, delay, phase, bands) or svd. Truth only scores. SIMULATED."""
import os, sys, numpy as np
os.environ.update(VILLA="G502", HARD="1"); sys.path[:0] = ["sim", "sim/lab"]
import villa as V, things_score as T
Hs = T.house_from_villa("G502"); W, D = Hs["W"], Hs["D"]; C0 = T.C0
base = "results/neon/raw_hollow_G502_%s_d100_%s_fb40.npz"
if sys.argv[1] == "svd":
    for side in ("west", "east"):
        a, b = np.load(base % (side, "none")), np.load(base % (side, "noext")); assert np.allclose(a["tx"], b["tx"])
        f = a["freqs"]; dep = np.arange(len(f)) * C0 / (2 * len(f) * (f[1] - f[0])) - float(a["dist"])
        def gate(H): h = np.fft.ifft(H, axis=1); h[:, ~((dep > 0.7) & (dep < 15.5))] = 0; return np.fft.fft(h, axis=1)
        Y, I = gate((a["H_hollow"] - b["H_hollow"]).astype(complex)), gate(b["H_hollow"].astype(complex))
        U, s, Vh = np.linalg.svd(Y, full_matrices=False); e = np.cumsum(s ** 2) / np.sum(s ** 2); tot = np.sum(np.abs(I) ** 2)
        for r in sorted({5, 20, 50, int(np.searchsorted(e, 0.9)) + 1, int(np.searchsorted(e, 0.99)) + 1}):
            P = U[:, :r]; Q = Vh[:r]
            left = 1 - np.sum(np.abs(P.conj().T @ I) ** 2) / tot; right = 1 - np.sum(np.abs(I @ Q.conj().T) ** 2) / tot
            print(f"SVD {side}: yard rank {r} holds {e[r - 1]:.1%} of yard energy; inside energy outside it: {left:.0%} (place pattern), {right:.0%} (tone pattern); yard/inside energy {10 * np.log10(np.sum(s ** 2) / tot):.1f} dB", flush=True)
    sys.exit()
t_in, eps = V.INT_T, V.HB_EPS
u = np.arange(0.5, D - 0.5, 0.25); d = np.arange(0.8, 17.5, 0.04)
PART = sys.argv[2:]  # wall <side> <dir>, then wall sum <dir>
def focus(P, dL, f0, S, m, ui, nw, scale):
    tx, rx, a = S["tx"][m], S["rx"][m], S["a"]; mid = 0.5 * (tx[:, 0] + rx[:, 0]); aper = np.clip(0.6 * (a + d), 0.5, 2.0); sel = np.flatnonzero(np.abs(mid - ui) < aper.max())
    off = np.abs(mid[sel] - ui)[:, None] / aper[None, :]; wg = np.where(off < 1, np.cos(np.pi / 2 * off) ** 2, 0).astype(np.float32); Y = (a + d)[None, :]; L = 0
    for ant in (tx[sel], rx[sel]):
        leg = np.sqrt((ant[:, 0:1] - ui) ** 2 + Y ** 2 + (ant[:, 2:3] - 2.15) ** 2).astype(np.float32); c = (Y / leg).astype(np.float32)
        L = L + leg + T.T_OUT * (np.sqrt(T.EPS_OUT - 1 + c * c) - c) + scale * t_in * nw[None, :] * (np.sqrt(eps - 1 + c * c) - c)
    idx = L / dL; i0 = np.clip(idx.astype(np.int32), 0, P.shape[1] - 2); fr = idx - i0; flat = sel[:, None] * P.shape[1] + i0
    v = P.ravel()[flat] * (1 - fr) + P.ravel()[flat + 1] * fr
    return (wg * v * np.exp(1j * np.float32(2 * np.pi * f0 / C0) * L).astype(np.complex64)).sum(0) / np.maximum(wg.sum(0), 1e-9)
res = {}
for side in ("west", "east"):
    if PART[0] not in (side, "sum"): continue
    S = T.load(base % (side, "noext"), 1); axis_w = [w for w in Hs["walls"] if w["axis"] == "y"]; place = (lambda x: x) if side == "west" else (lambda x: W - x)
    walls = [(place(w["at"]), w) for w in axis_w]
    inwall = lambda w, ui: w["a"] < ui < w["b"] and not any(a - 0.2 < ui < b + 0.2 for a, b, _ in w["doors"])
    rows = [np.flatnonzero(np.abs(S["tx"][:, 2] - h) < 0.01) for h in (2.0, 2.3)]; every = np.arange(len(S["tx"]))
    bands = [None] + [slice(k * 100, k * 100 + 101) for k in range(4)]; comp = [T.compress(S["H"] if b is None else S["H"][:, b], S["f"] if b is None else S["f"][b]) for b in bands]
    cache = f"{PART[1]}/rows_{side}.npz"
    M = {k: np.zeros((len(u), len(d))) for k in ("base", "phase", "bands", "delay0.5", "delay1", "delay1.5")}
    for i, ui in enumerate(u if PART[0] != "sum" else []):
        nw = np.array([sum(inwall(w, ui) and x + 0.1 < dd for x, w in walls) for dd in d], np.float32); z = np.zeros_like(nw)
        r = [focus(*comp[0], S, m, ui, z, 1) for m in rows]; M["base"][i] = (np.abs(r[0]) ** 2 + np.abs(r[1]) ** 2) / 2
        M["phase"][i] = np.abs(focus(*comp[0], S, every, ui, z, 1)) ** 2
        M["bands"][i] = np.mean([np.abs(focus(*c, S, m, ui, z, 1)) ** 2 for c in comp[1:] for m in rows], 0)
        for s in (0.5, 1, 1.5): M[f"delay{s:g}"][i] = np.mean([np.abs(focus(*comp[0], S, m, ui, nw, s)) ** 2 for m in rows], 0)
    if PART[0] != "sum": np.savez(cache, **M); sys.exit()
    M = dict(np.load(cache))
    for k, X in M.items():
        Xdb = 10 * np.log10(X + 1e-30)
        for i, ui in enumerate(u):
            back = np.ones(len(d), bool); back &= (d > 1) & (d < W - 0.6)
            for x, w in walls: back &= np.abs(d - x - 0.1) > 0.45
            bg = np.percentile(Xdb[i, back], 90)
            for x, w in walls:
                if inwall(w, ui):
                    j = (d >= x - 0.1) & (d <= x + 0.55); nfront = sum(inwall(o, ui) and y < x - 0.1 for y, o in walls)
                    res.setdefault(k, []).append((Xdb[i, j].max() - bg, nfront))
            if k == "base":
                nfar = sum(inwall(w, ui) for x, w in walls); j = (d >= W - 0.45) & (d <= W + 0.35 + 0.25 * nfar); out = (d > W + 1.0) & (d < W + 2.4)
                res.setdefault("far", []).append((Xdb[i, j].max() - Xdb[i, out].max(), nfar))
far = np.array(res.pop("far"))
for n in range(int(far[:, 1].max()) + 1):
    x = far[far[:, 1] == n, 0]
    if len(x): print(f"FAR wall behind {n} inner walls ({len(x)} places): peak above the strongest beyond the house, median {np.median(x):.0f} dB; share over 0/6/10 dB " + "/".join(f"{np.mean(x > t):.0%}" for t in (0, 6, 10)))
ref = np.array(res["base"])
for k, v in res.items():
    v = np.array(v); deep = v[:, 1] >= 1
    print(f"INNER {k:9s}: wall over column background median {np.median(v[:, 0]):5.1f} dB, share over 0/6 dB {np.mean(v[:, 0] > 0):.0%}/{np.mean(v[:, 0] > 6):.0%} | behind 1+ walls ({deep.sum()}): median change from base {np.median(v[deep, 0] - ref[deep, 0]):+.1f} dB")
