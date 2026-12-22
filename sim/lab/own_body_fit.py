"""Take the copy of the outer wall by the radar's own plate out of a profile with ONE filter for the whole walk. Simulated profile (scan_small.py) plus calculated copy.
Truth: at each place the plate (45 cm wide) sees the outer wall up to 22 cm to either side, so the copy is the wall echo twice, summed over the plate with its curved phase, not simply squared at the place. Height part from own_body_tilt.height (tilt possible), one unknown gain and a 2 cm shift for each band part, random sway of the panel (5 mm).
Fit: least squares over the walk, for each height pair and band part: a few taps on (wall echo at the place) x (profile at depth minus a), with or without a steady part beside it that is NOT taken out.
Usage: VILLA=G501 [TILT=0] python own_body_fit.py [all | 'taps,blur,steady']"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]; os.environ.setdefault("HARD", "1"); import numpy as np, villa as V, own_body_tilt as T; from wall_budget import slab, g
v = os.environ["VILLA"]; TILT = float(os.environ.get("TILT", 0)); C = .299792458; med = lambda q: 10 * np.log10(np.median((np.abs(q) ** 2).mean((0, 2, 3)))); DD = .2
def load(side):
    q = np.load(f"results/oneside/around/profile/{v}_{side}.npz"); P = q["S"] / np.maximum(q["n"], 1e-9)[:, :, None, None]; L = 15. if side in ("back", "boom") else V.OUT["depth"]; ok = (q["x"] > .3) & (q["x"] < L - .3); return P[:, ok], q["x"][ok], q["d"], q["f"], float(q["dist"])
def blur(A, w, x):                                    # A place first; weights w(u) over the plate, wall point at x + u / 2
    return sum(k * np.array([np.interp(x + u / 2, x, A[..., i].real) + 1j * np.interp(x + u / 2, x, A[..., i].imag) for i in range(A.shape[-1])]).T for u, k in w)
def wallecho(P, d): e = P[:, :, np.abs(d) < .1]; return np.take_along_axis(e, np.abs(e).argmax(2)[:, :, None], 2)[:, :, 0]
def truth(P, x, d, f, a, rng):
    r = wallecho(P, d); m = np.median(np.abs(r), 1); out = np.zeros_like(P); k = int(round(a / (d[1] - d[0]))); us = np.linspace(-.225, .225, 19); src = np.where(d[None, None, :, None] < .6, P, 0)
    for p in range(len(P)):
        for b in range(4):
            F = np.linspace(f[b], f[b + 1], 9); z = T.PAIRS[p % 3]; H = T.height(a, TILT, *z); H = np.interp(F, T.F, H.real) + 1j * np.interp(F, T.F, H.imag); wall = np.sqrt(np.mean(abs(slab(F * 1e9, *g("out"), .2)[0]) ** 2)); fc = F.mean()
            K = [(u, .025 * np.exp(-2j * np.pi * fc / C * u * u / (2 * a))) for u in us]; gain = np.sqrt(np.mean(abs(H) ** 2)) * fc / C / (2 * a) * np.exp(2j * np.pi * rng.random()) * np.exp(-4j * np.pi * fc * .02 / C)
            A = r[p, :, b][:, None] / m[p, b] * wall * src[p, :, :, b]; B = np.zeros_like(A)
            for u, w in K: i = np.clip(np.interp(x + u / 2, x, np.arange(len(x))), 0, len(x) - 1); lo = np.floor(i).astype(int); hi = np.minimum(lo + 1, len(x) - 1); t = (i - lo)[:, None]; B += w * ((r[p, lo, b][:, None] * (1 - t) + r[p, hi, b][:, None] * t) / m[p, b] * wall) * (src[p, lo, :, b] * (1 - t) + src[p, hi, :, b] * t)
            out[p, :, k:, b] = B[:, :P.shape[2] - k] * gain
    return out
def fit(D, x, d, a, taps, wide, steady):
    r = wallecho(D, d); k = int(round(a / (d[1] - d[0]))); at = np.flatnonzero(np.abs(d - a) < DD); est = np.zeros_like(D[:, :, at])
    for p in range(len(D)):
        for b in range(4):
            base = r[p, :, b][:, None] * D[p, :, :, b]; s = np.max(np.abs(base)); base = base / s; cols = []
            for w in range(wide + 1):
                q = base if w == 0 else np.array([np.convolve(base[:, i], np.ones(2 * w + 1) / (2 * w + 1), "same") for i in range(base.shape[1])]).T
                cols += [q[:, at - k + t].ravel() for t in taps]
            n = len(cols)
            if steady: ph = r[p, :, b] / np.abs(r[p, :, b]); med_ = ph / (ph[len(ph) // 2]); cols += [np.outer(med_ if steady == 2 else np.ones(len(x)), np.eye(len(at))[i]).ravel() for i in range(len(at))]
            A = np.array(cols).T; h = np.linalg.lstsq(A, D[p][:, at, b].ravel(), rcond=1e-3)[0]; est[p, :, :, b] = (A[:, :n] @ h[:n]).reshape(len(x), -1)
    return est, at
def run(side, forms, seeds=(1, 2, 3)):
    P, x, d, f, a = load(side); fc = (f[:-1] + f[1:]) / 2; top = 10 * np.log10(np.median((np.abs(wallecho(P, d)) ** 2).mean((0, 2)))); res = {}
    for sd in seeds:
        rng = np.random.default_rng(sd); c = truth(P, x, d, f, a, rng); s = rng.normal(0, .005, len(x))[None, :, None, None]; e1 = np.exp(-4j * np.pi * s * fc / C); Q, c = P * e1, c * e1 ** 2
        pulse = np.zeros((1, len(d), 4), complex)              # a flat wall at depth a as scan_small.py would show it: tones with the same window
        for b in range(4): ff = np.linspace(f[b], f[b + 1], 101) * 1e9; h = np.hanning(103)[1:-1]; pulse[0, :, b] = (np.exp(4j * np.pi * np.outer(d - a, ff) / (C * 1e9)) @ h) / h.sum() * np.exp(2j * np.pi * rng.random())
        W = np.broadcast_to(pulse[None], (len(P), 1, len(d), 4)) * e1 * 10 ** (top / 20 - 43 / 20)
        rr = np.abs(wallecho(P, d)); W2 = W * np.where(rr > 1.6 * np.median(rr, 1)[:, None], .1, 1.)[:, :, None]      # second made-up wall: gone behind strongly reflecting windows
        at = np.flatnonzero(np.abs(d - a) < DD); mean = c[:, :, at] - c[:, :, at].mean(1)[:, None]; res.setdefault("copy", []).append(med(c[:, :, at]) - top); res.setdefault("walk mean", []).append(med(mean) - top); res.setdefault("scan now", []).append(med(P[:, :, at]) - top)
        for F in forms:
            E, at = fit(Q + c, x, d, a, *F); Ew, _ = fit(Q + c + W, x, d, a, *F); left = c[:, :, at] - E; dW = W[:, :, at] - (Ew - E); u = np.conj(W[:, :, at]); loss = 20 * np.log10(abs((dW * u).sum()) / (abs(u) ** 2).sum()); Ev, _ = fit(Q + c + W2, x, d, a, *F); d2 = W2[:, :, at] - (Ev - E); u2 = np.conj(W2[:, :, at]); res.setdefault(F, []).append((med(left) - top, loss, 20 * np.log10(abs((d2 * u2).sum()) / (abs(u2) ** 2).sum())))
    return res
if __name__ == "__main__":
    A = sys.argv[1] if len(sys.argv) > 1 else "all"; one, three = (0,), (-2, 0, 2)
    forms = [(t, w, s) for t in (one, three) for w in (0, 1) for s in (0, 1, 2)] if A == "all" else [((one, three)[int(A.split(",")[0]) == 3], int(A.split(",")[1]), int(A.split(",")[2]))]
    for side in ("west", "east", "back") + (("boom",) if v == "G502" else ()):
        R = run(side, forms); print(f"{v} {side}, tilt {TILT:.0f}: dB under the outer wall, middle of the places: " + ", ".join(f"{k} {np.mean(R[k]):.1f}" for k in ("copy", "walk mean", "scan now")))
        for F in forms: q = np.array(R[F]); print(f"    taps {len(F[0])}, blur {F[1]}, steady part {F[2]}: left {q[:, 0].mean():6.1f} ({q[:, 0].min():.1f} to {q[:, 0].max():.1f}), better than the walk mean by {np.mean(R['walk mean']) - q[:, 0].mean():5.1f} | made-up wall loses {-q[:, 1].mean():5.1f} dB, with gaps at windows {-q[:, 2].mean():5.1f} dB")
