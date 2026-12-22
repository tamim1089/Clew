"""Walls from straight-through lines (through.py). Simulated.
Each line's first arrival comes later than the straight distance by t (sqrt(eps - sin^2) - cos) for every wall it crosses. Unknown: how much wall there is at each 0.1 m step across the
house, in 0.5 m pieces along it, for walls parallel to x and to y. Solved with non-negative least squares plus a small cost per piece (sparse), so it can only add walls that the delays ask for.
Usage: VILLA=G104 HARD=1 python through_plan.py [suffix]    env T: seconds per link, SNR: least level over noise (dB)"""
import os, sys, json
import numpy as np, villa as V, around as A, oneside as O, plan4 as P
from scipy.optimize import nnls
C0 = 299792458.0; NAME = os.environ["VILLA"]; T = float(os.environ.get("T", 0.5)); SNR = float(os.environ.get("SNR", 13)); LAM = float(os.environ.get("LAM", 0.02)); STEP, PIECE = 0.1, 0.5


def arrivals(suf=""):
    z = np.load(os.path.join(O.DATA, f"through_{NAME}{suf}.npz")); H, tx, rx, F = z["H"], z["tx"], z["rx"], z["freqs"]; d = np.linalg.norm(tx - rx, axis=1)
    Hn, s = O.add_noise(H, F, T, np.random.default_rng(3)); w = np.hanning(len(F)); L = np.arange(-0.3, 3.0, 0.01); E = np.exp(2j * np.pi * np.outer(L, F) / C0) * w
    p = np.abs((Hn * np.exp(2j * np.pi * d[:, None] * F / C0)) @ E.T) / w.sum(); n = s * np.sqrt((w ** 2).sum()) / w.sum(); th = n * 10 ** (SNR / 20)
    ok = p > np.maximum(th, 0.25 * p.max(1)[:, None]); pk = np.zeros_like(ok); pk[:, 1:-1] = (p[:, 1:-1] >= p[:, :-2]) & (p[:, 1:-1] >= p[:, 2:]) & ok[:, 1:-1]
    i = pk.argmax(1); return tx, rx, d, np.where(pk.any(1), L[i], np.nan), 20 * np.log10(p.max(1) / n)


def true_delay(tx, rx, grp=None):
    """Extra path from the real walls crossed at the line's height (check only)."""
    e = np.zeros(len(tx)); u = rx - tx; n = np.linalg.norm(u, axis=1)
    for w in V.WALLS + V.BEHIND + [V.BOUNDARY]:
        k = 1 if w["axis"] == "x" else 0; 
        with np.errstate(divide="ignore", invalid="ignore"): s = (w["at"] - tx[:, k]) / u[:, k]
        al = tx[:, 1 - k] + s * u[:, 1 - k]; z = tx[:, 2] + s * u[:, 2]; hit = np.zeros(len(tx), bool)
        for a, b, z0, z1 in V.wall_pieces(w): hit |= (s > 0) & (s < 1) & (al >= a) & (al <= b) & (z >= z0) & (z <= z1)
        c = np.abs(u[:, k]) / n; e += hit * w["t"] * (np.sqrt(V.HB_EPS - 1 + c ** 2) - c)
    return e


def system(tx, rx):
    """One column per possible wall piece (axis, at, from, to); inner walls only, 0.1 m thick."""
    u = rx - tx; n = np.linalg.norm(u, axis=1); cols, names = [], []
    for ax, k, depth, width in (("x", 1, A.DEPTH, A.W), ("y", 0, A.W, A.DEPTH)):
        c = np.abs(u[:, k]) / n; ex = 0.1 * (np.sqrt(V.HB_EPS - 1 + c ** 2) - c)
        for at in np.arange(0.6, depth - 0.5, STEP):
            with np.errstate(divide="ignore", invalid="ignore"): s = (at - tx[:, k]) / u[:, k]
            al = tx[:, 1 - k] + s * u[:, 1 - k]; hit = (s > 0) & (s < 1)
            for a in np.arange(0, width, PIECE):
                m = hit & (al >= a) & (al < a + PIECE)
                if m.sum() >= 3: cols.append(m * ex); names.append((ax, round(float(at), 2), round(float(a), 2), round(float(min(a + PIECE, width)), 2)))
    return np.array(cols).T, names


if __name__ == "__main__":
    tx, rx, d, e, snr = arrivals(sys.argv[1] if len(sys.argv) > 1 else ""); t = true_delay(tx, rx); ok = np.isfinite(e); hor = np.abs(tx[:, 0] - rx[:, 0]) > 17
    for n, m in (("west to east", hor), ("front to back", ~hor)): r = (e - t)[m & ok]; print(NAME, n, f"{m.sum()} lines, heard {(m & ok).mean() / m.mean():.2f}, SNR median {np.median(snr[m]):.0f} dB; delay minus true: median {np.median(r):+.3f} m, within 3 cm {np.mean(np.abs(r) < .03):.2f}, within one wall (4 cm) {np.mean(np.abs(r) < .042):.2f}")
