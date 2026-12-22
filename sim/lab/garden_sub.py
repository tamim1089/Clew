"""Take the garden wall's copies out of the small scan copies, fine form (a place every 0.1 m). Simulated scans. No floor plan is used, only gap and walking distance.
Ways: GAP = house, garden wall, house. 2 GAP - a = the same with one more garden wall bounce. 2 GAP = house three times.
Pattern, order 2: the two house bounces of a pair lie apart along the wall by up to its spacing times GAP/(a + GAP), and in height for pairs of two heights. So the pattern is a sum of products R(x - s) R(x + s), and for a mixed pair also R(low, low) R(high, high). R = outer wall echo there, band window taken off.
Ground: wall plus ground (double bounce) stands at root(l^2 + h^2) - l behind each echo, l = way to it, h = middle height of the pair. Copy = R^2 (1 + p2 at the copy's own distance), and where R itself holds the outer wall's partner (foot rows, inside GATE) R^2 has 2 p1 at the wrong distance. Both are patterns R(x) R(x) moved by a known distance, with a free number each (since 2026-12-22 11:50).
One complex number per product, per height pair, for the whole side; places that differ count less. Order 1 = outer wall echo itself (control)."""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
from up_subtract import C0, tones, spec, pic
STEP = (0, 1, 2, 3); GATE = .25; HALF = .16; WIDTH = HALF

def outer(S, d, F):
    g = np.abs(d) < GATE; w = np.hanning(len(F) + 2)[1:-1][:, None]; return spec(S[:, :, g], d[g], F) / w      # height, place, tone, band

def shifted(R, k):
    """R moved by k places, the ends repeated"""
    i = np.clip(np.arange(R.shape[0]) + k, 0, R.shape[0] - 1); return R[i]

def products(R, z, i, power, steps=STEP):
    """List of patterns (place, tone, band) for height pair i. z: heights of the pairs."""
    if power == 1: return [R[i]]
    eq = {round(float(p[0]), 2): k for k, p in enumerate(z) if abs(p[0] - p[1]) < .01}; a, b = (eq.get(round(float(v), 2), i) for v in z[i]); out = []
    for A, B in {(i, i), (a, b)}:
        for s in steps: out.append(.5 * (shifted(R[A], -s) * shifted(R[B], s) + shifted(R[A], s) * shifted(R[B], -s)))
    return out if power == 2 else [q * R[i] for q in out]

def behind(l, h): return float(np.hypot(l, h) - l)

def moves(a, D, h):
    """Distances behind a copy at depth D where its ground echoes stand: its own, and the one the outer wall's echo brings along."""
    own, wall = behind(a + D, h), behind(a, h); return [own] + ([wall] if wall < GATE and abs(wall - own) > .004 else [])

def fit(Y, B, ridge=1e-3, rounds=12):
    """Y place x n, B place x n x k. Every place weighs the same whatever its strength, bad places count less. Returns numbers and the misfit per place."""
    s = np.linalg.norm(Y, axis=1) + 1e-30; m = np.linalg.norm(B, axis=(1, 2)) + 1e-30; s = np.maximum(s, .1 * np.median(s)); n = np.linalg.norm(B / m[:, None, None], axis=(0, 1)) + 1e-30; r = 1 / s
    for _ in range(rounds):
        A = (B * r[:, None, None] / n).reshape(-1, B.shape[2]); G = A.conj().T @ A; c = np.linalg.solve(G + ridge * np.trace(G).real / len(G) * np.eye(len(G)), A.conj().T @ (Y * r[:, None]).ravel()) / n
        e = np.linalg.norm(Y - B @ c, axis=1) / s; r = 1 / s / np.sqrt(np.maximum(e, .3 * np.median(e)) + 1e-12)
    return c, e

def uneven(S, d, limit=3., reach=4):
    """Places (yes/no) where the outer wall's echo is more than limit dB off its middle along the walk, or within reach places of one: windows, doors, units. Seen by the radar itself, no plan."""
    A = 20 * np.log10(np.abs(S[:, :, np.abs(d) < .12].sum(-1)).max(2) + 1e-12); o = np.abs(A - np.median(A, axis=1)[:, None]).max(0) > limit; return np.convolve(o, np.ones(2 * reach + 1), "same") > 0

def clean(S, x, d, f, z, a, g, power=0, steps=STEP, ground=True):
    """S height, place, depth, band. power 0 = the rule: even places with order 1, uneven places with order 2, each group with its own numbers (chosen on G501, 2026-12-22 12:58). 2GAP always with order 1: order 3 there put false energy on the depths behind it and hid two walls of G501. 1 or 2 = that order everywhere (controls).
    Returns the cleaned picture and the misfit per copy (height, place)."""
    F = tones(f, 33); w = np.hanning(len(F) + 2)[1:-1][:, None]; R = outer(S, d, F); R = R / np.median(np.abs(R)); Z = S.copy(); E = {}; al = np.ones(len(x), bool); u = uneven(S, d); groups = [(al, power)] if power else [(m, p) for m, p in ((~u, 1), (u, 2)) if m.sum() > 9]
    for name, D in (("GAP", g), ("2GAP-a", 2 * g - a), ("2GAP", 2 * g)):
        if D > d[-1] - HALF: continue
        near = [q for q in (g, 2 * g - a) if q != D and abs(q - D) < 2 * HALF]; E[name] = np.full((len(S), len(x)), np.nan)      # the copy beside it is fitted at the same time
        for i in range(len(S)):
            T = moves(a, D, float(np.mean(z[i]))) if ground else []; k = (d > D - HALF - .3) & (d < D + max([HALF + .3] + [t + HALF for t in T]))
            for m, pw in groups:
                Q = products(R, z, i, 1 if name == "2GAP" else pw, steps); mv = lambda q, D_: pic(w * q * np.exp(-4j * np.pi * F * D_ / C0), d[k], F)[m]; P = [mv(q, D) for q in Q] + [mv(Q[0], D + t) for t in T]; own = len(P)
                for q_ in near: P += [mv(q, q_) for q in products(R, z, i, pw, steps)]
                B = np.stack([q.reshape(m.sum(), -1) for q in P], -1); y = Z[i][m]; c, e = fit(y[:, k].reshape(len(y), -1), B); y[:, k] -= (B[..., :own] @ c[:own]).reshape(len(y), k.sum(), 4); Z[i][m] = y; E[name][i, m] = e
    return Z, E

def selftest():
    """Ray optics by hand: outer wall with a metal window from 4 to 5.5 m, pairs up to 0.5 m apart, profile() of the real tool. rho: strength of wall plus ground against the wall (0.056 = -25 dB, found by the lead at one spot)."""
    from scan_small import profile
    F = np.linspace(1.6e9, 4.8e9, 401); a, g = 1.83, 2.08; X = np.arange(0, 10, .05); fe = np.array([1.6, 2.4, 3.2, 4., 4.8]) * 1e9; refl = lambda x: np.where((x > 4) & (x < 5.5), .95, .3)
    for zs in ((.35, .65), (1.5, 1.8), (2.0, 2.3)):
        q = np.array([(u, o, z0, z1) for u in X for o in (.025, .125, .225, .325, .425) for z0, z1 in ((zs[0], zs[0]), (zs[0], zs[1]), (zs[1], zs[1]))]); t = np.c_[q[:, 0], np.full(len(q), -a), q[:, 2]]; r = np.c_[q[:, 0] + q[:, 1], t[:, 1], q[:, 3]]; s = q[:, 1]; dz, hz = q[:, 3] - q[:, 2], q[:, 2] + q[:, 3]; fr = a / (2 * a + 2 * g)
        for rho in (0., .056):
            H = 0
            for A, l in ((refl(q[:, 0] + s / 2), a), (-.3 * refl(q[:, 0] + s * fr) * refl(q[:, 0] + s * (1 - fr)), a + g)):
                for b, h in ((1., dz), (-rho, hz)): L = np.sqrt(s ** 2 + 4 * l * l + h * h); H = H + (b * A / L)[:, None] * np.exp(-2j * np.pi * np.outer(L, F) / C0)
            x, d, Z, S = profile(H, t, r, F, a, 10., 6.); S = S.astype(complex); lv = lambda S, D: 20 * np.log10(np.abs(S[:, :, np.abs(d - D) < .1].sum(-1)).max(2) + 1e-12); w = (x > 4.4) & (x < 5.1); pl = ((x > .8) & (x < 3.4)) | ((x > 6.1) & (x < 9)); out = []
            for nm, kw in (("order 1", dict(power=1, ground=False)), ("order 2", dict(power=2)), ("the rule", {})):
                C, _ = clean(S, x, d, fe, Z, a, g, **kw); out.append(f"{nm} " + ", ".join(f"{np.median((lv(S, g) - lv(C, g))[:, m]):.0f}" for m in (pl, w)) + " / ground of the copy " + ", ".join(f"{np.median(np.concatenate([(lv(S, g + behind(a + g, np.mean(Z[i]))) - lv(C, g + behind(a + g, np.mean(Z[i]))))[i][m] for i in range(len(Z))])):.0f}" for m in (pl, w)))
            print(f"heights {zs}, ground {20 * np.log10(rho + 1e-9):.0f} dB; copy falls plain, window: " + "; ".join(out), flush=True)
if __name__ == "__main__": selftest()
