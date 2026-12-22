"""Take the neighbour's copies out of the small scan copies (scan_small.py). Simulated scans.
Copy at d - a = outer wall echo squared, copy at d = outer wall echo cubed (the neighbour's wall is taken as built like ours), each times a short filter for the whole side and one complex number that changes slowly along the walk.
Only the outer wall echo at the same place and the neighbour's distance are used, no floor plan. The plan is used only for scoring.
Usage: python sim/lab/up_subtract.py [win metres] [taps]"""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
C0 = 299792458.0

def load(side, villa=None):
    from scan_small import wide; q = np.load(f"results/oneside/around/profile/{villa or os.environ['VILLA']}_{side}.npz"); S, x = wide(q["S"], q["x"]); return S[3:].astype(complex), x, q["d"], q["f"] * 1e9, float(q["dist"])

def spec(S, d, F):
    """depth picture (..., depth, band) -> tones (..., tone, band); F: tones x band"""
    return np.stack([S[..., b] @ np.exp(-4j * np.pi * np.outer(d, F[:, b]) / C0) for b in range(4)], -1)
def pic(G, d, F, dd=.03):
    """tones -> depth picture, inverse of spec inside the band"""
    df = F[1, 0] - F[0, 0]; return np.stack([G[..., b] @ np.exp(4j * np.pi * np.outer(F[:, b], d) / C0) for b in range(4)], -1) * dd * 2 * df / C0

def tones(f, n=33): return np.stack([np.linspace(a, b, n + 2)[1:-1] for a, b in zip(f[:-1], f[1:])], 1)

def model(S, d, F, D, order, taps, gate=(-.3, .7)):
    """Basis pictures: outer wall echo to the given power, moved to depth D, with small extra shifts."""
    g = (d >= gate[0]) & (d < gate[1]); T = spec(S[..., g, :], d[g], F)
    w = np.hanning(len(F) + 2)[1:-1][:, None]; R = T / w; R = R / np.median(np.abs(R), axis=(-2, -1), keepdims=True)      # band window taken off, strength one
    B = w * R ** order; return [pic(B * np.exp(-4j * np.pi * F * (D + e) / C0), d, F) for e in taps]

def subtract(S, x, d, f, D, order, win=2., taps=(-.04, -.02, 0, .02, .04), half=.45, pattern=None):
    """Returns the copy's predicted picture. Fit: robust, one filter per height pair for the side, then one number per place from a window.
    pattern: None = the outer wall echo at the same place. Or a measured echo of the neighbour's wall (radar turned round), tones as from spec() with its own depth taken as 0: height x tone x band, or height x place x tone x band. Then the place-to-place strength is free (set win)."""
    F = tones(f); k = np.abs(d - D) < half; M = np.zeros_like(S)
    for z in range(len(S)):
        B = np.stack([pic(np.broadcast_to(pattern[z], (len(x), *F.shape)) * np.exp(-4j * np.pi * F * (D + e) / C0), d[k], F) for e in taps] if pattern is not None else [b[:, k] for b in sum((model(S[z], d, F, D, o, taps) for o in np.atleast_1d(order)), [])], -1); Y = S[z][:, k]; r = np.ones(Y.shape[0])
        nrm = np.linalg.norm(B.reshape(len(x), -1), axis=1) + 1e-30                                       # per place
        for _ in range(8):                                                                               # places that do not fit count less
            A = (B * r[:, None, None, None]).reshape(-1, B.shape[-1]); y = (Y * r[:, None, None]).ravel(); G = A.conj().T @ A; c = np.linalg.solve(G + 1e-4 * np.trace(G) / len(G) * np.eye(len(G)), A.conj().T @ y)
            e = np.linalg.norm((Y - B @ c).reshape(len(x), -1), axis=1); r = 1 / np.sqrt(np.maximum(e, np.median(e) * .3))
        P = B @ c; p = P.reshape(len(x), -1); yy = Y.reshape(len(x), -1); num, den = (p.conj() * yy).sum(1), (np.abs(p) ** 2).sum(1); q = np.ones(len(x), complex)
        if win:
            for i in range(len(x)): w = np.clip(1 - np.abs(x - x[i]) / win, 0, None); q[i] = (w * num).sum() / (w * den).sum()
        M[z][:, k] = P * q[:, None, None]
    return M

def subtract_free(S, x, d, f, D, half=.45, gate=(-.3, .3), use=None, pattern=None):
    """Second way: the copy divided by the outer wall echo is the same at every place, tone by tone. Robust mean of that ratio over the whole side (places that differ count less), times the echo at each place.
    A wall inside the depth window that covers more than about half of the side is taken away too."""
    F = tones(f); k = np.abs(d - D) < half; g = (d >= gate[0]) & (d < gate[1]); M = np.zeros_like(S); sh = np.exp(-4j * np.pi * F * D / C0); use = np.ones(len(x), bool) if use is None else use
    for z in range(len(S)):
        T = (spec(S[z][:, g], d[g], F) if pattern is None else np.broadcast_to(pattern[z], (len(x), *F.shape))) * sh; Y = spec(S[z][:, k], d[k], F); h = np.median(np.abs(T), axis=(1, 2))[use]; r = np.ones(use.sum())
        for _ in range(15): w = (r * 1.)[:, None, None]; c = (w * T[use].conj() * Y[use]).sum(0) / ((w * np.abs(T[use]) ** 2).sum(0) + 1e-6 * (w * np.abs(T[use]) ** 2).sum(0).max()); e = np.sqrt((np.abs(Y[use] - T[use] * c) ** 2).sum((1, 2))) / h; r = 1 / h ** 2 / np.maximum(e, np.median(e) * .3)
        M[z][:, k] = pic(T * c, d[k], F)
    return M

def level(S, ref): return 20 * np.log10(np.sqrt((np.abs(S) ** 2).sum(-1).mean(0)) / ref + 1e-9)

if __name__ == "__main__":
    import villa as V; sel = [float(v) for v in sys.argv[1:]]; W, Dp = 15., V.OUT["depth"]
    for side in ("back", "east"):
        S, x, d, f, a = load(side); n = V.OUT["neighbours"][side]; ref = np.sqrt((np.abs(S[:, :, np.abs(d) < .2]) ** 2).sum(-1).mean(0)).max(1)[:, None]
        F = tones(f); t = pic(spec(S, d, F), d, F); print(side, "round trip error dB", round(20 * np.log10(np.linalg.norm(t - S) / np.linalg.norm(S)), 1))
        ok = (x > .5) & (x < (W if side == "back" else Dp) - .5) & (x > n["a"] + .3) & (x < n["b"] - .3)
        for nm, D, o in (("d-a", n["d"] - a, 2), ("d", n["d"], 3)):
            k = np.abs(d - D) < .12; full = lambda q: 20 * np.log10(np.abs(q.sum(-1)).mean(0) / np.abs(S.sum(-1))[:, :, np.abs(d) < .1].mean(0).max(1)[:, None] + 1e-9)
            for win in (0, 4., 2., 1.):
                for taps in ((0,), (-.02, 0, .02), (-.04, -.02, 0, .02, .04)):
                    for order in (1, o):
                        M = subtract(S, x, d, f, D, order, win, taps); L0, L1 = level(S, ref)[:, k].max(1)[ok], level(S - M, ref)[:, k].max(1)[ok]
                        print(f"  copy {nm} {D:.2f} win {win} taps {len(taps)} power {order}: {np.median(L0):.1f} -> {np.median(L1):.1f} dB (quarter {np.percentile(L1,25):.1f}, {np.percentile(L1,75):.1f})", flush=True)
