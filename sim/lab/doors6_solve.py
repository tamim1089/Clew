"""Echo strength along a wall line, solved from the raw side scan. Simulated.
The echo of a wall is the sum of its strips: each 0.1 m strip sends back g(u) times a known wave (delay through the outer wall, spreading, height summed by stationary phase). g is solved by damped least squares from all pairs at one antenna height at once, so neighbouring strips do not smear into each other more than the wavelength forces.
Only echoes within GATE of the line's own delay are used; after that cut a few tones hold everything, which keeps the sum small.
Then low rows are divided by the row above the doors (2.9 to 3.2 m): what both have in common (loss in walls in front, joints) goes out.
Self test on a computed wall with a hole, by a separate 3D sum over small tiles: python doors6_solve.py test"""
import sys
import numpy as np
C0 = 299792458.0; CELL = .1; GATE = .9; NT = 36                      # GATE: half width in path length, m


def path(px, dist, u, d, eps, t):
    """One way path length from antennas at px to strips u at depth d, with the outer wall's extra delay."""
    r = np.hypot(px[:, None] - u[None], d + dist); c = (d + dist) / r; return r, r + t * (np.sqrt(eps - (1 - c * c)) - c), c


def gate(H, f, L0):
    """Keep path lengths within GATE of L0 (one per pair) and return few tones, delay L0 taken off."""
    k = 2 * np.pi * f / C0; w = np.hanning(len(f)); ft = np.linspace(f[0], f[-1], NT); s = np.arange(-GATE, GATE + 1e-9, .02); X = (H * np.exp(1j * k * L0[:, None]) * w) @ np.exp(1j * np.outer(k, s)); return (X * np.cos(np.pi / 2 * s / GATE) ** 2) @ np.exp(-1j * np.outer(s, 2 * np.pi * ft / C0)) * .02, ft


def solve(H, tx, rx, f, d, u, late=0, eps=1., t=0., damp=.03):
    """(g complex per strip, share of the gated echo explained). tx, rx: positions along the wall; dist is taken from the caller through d (d counted from the antennas when dist is 0)."""
    mid = (tx + rx) / 2; m = (mid > u[0] - 1.5) & (mid < u[-1] + 1.5); H, tx, rx, mid = H[m], tx[m], rx[m], mid[m]; late = np.zeros(len(u)) + late
    r1, l1, c1 = path(tx, 0., u, d, eps, t); r2, l2, c2 = path(rx, 0., u, d, eps, t); L = l1 + l2 + 2 * late; near = np.abs(mid[:, None] - u).argmin(1); base = path(mid, 0., np.zeros(1), 0, 1., 0)[0][:, 0] * 0 + 2 * d + 2 * t * (np.sqrt(eps) - 1) + 2 * late[near]; Y, ft = gate(H, f, base); dl = L - base[:, None]
    win = np.where(np.abs(dl) < GATE, np.cos(np.pi / 2 * np.clip(dl / GATE, -1, 1)) ** 2, 0) * (c1 + c2) / 2 / np.sqrt(r1 * r2 * (r1 + r2)); h = np.interp(ft, f, np.hanning(len(f))); A = np.zeros((len(u), len(u)), complex); b = np.zeros(len(u), complex); e = 0; K = []
    scale = np.vdot(h, h).real
    for j, q in enumerate(ft):
        k = 2 * np.pi * q / C0; M = win * np.exp(-1j * k * dl) * h[j] * np.sqrt(k); A += M.conj().T @ M; b += M.conj().T @ Y[:, j]; e += np.vdot(Y[:, j], Y[:, j]).real
    g = np.linalg.solve(A + damp * np.trace(A).real / len(u) * np.eye(len(u)), b); return g, float((2 * np.vdot(g, b).real - np.vdot(g, A @ g).real) / e)


def joint(rows, d, u, late=0, eps=1., t=0., damp=.03, layers=(), basis=1., weights=None):
    """One g for several antenna heights together (they add in step, noise and height dependent copies do not), with false lines beside the wall fitted at the same time. rows: [(H, tx, rx, f, height difference sender to receiver)]. d counts from the antennas.
    layers: depth shifts of the false lines; each has its own strength that may change only slowly along the wall (one value per basis m, joined by straight lines)."""
    n = len(u); late = np.zeros(n) + late; q = np.arange(u[0], u[-1] + basis, basis); B = np.clip(1 - np.abs(u[:, None] - q) / basis, 0, None); N = n + len(layers) * len(q); A = np.zeros((N, N), complex); b = np.zeros(N, complex)
    for i, (H, tx, rx, f, dz) in enumerate(rows):
        wt = 1. if weights is None else weights[i]
        if wt <= 0: continue
        mid = (tx + rx) / 2; m = (mid > u[0] - 1.5) & (mid < u[-1] + 1.5); Hm, a, c, mid, z = H[m], tx[m], rx[m], mid[m], dz[m]; near = np.abs(mid[:, None] - u).argmin(1); base = 2 * d + 2 * t * (np.sqrt(eps) - 1) + 2 * late[near]; Y, ft = gate(Hm, f, base); h = np.interp(ft, f, np.hanning(len(f))); G = []
        for o in (0.,) + tuple(layers): r1, l1, c1 = path(a, 0., u, d + o, eps, t); r2, l2, c2 = path(c, 0., u, d + o, eps, t); dl = l1 + l2 + z[:, None] ** 2 / (2 * (r1 + r2)) + 2 * late - base[:, None]; G.append((dl, np.where(np.abs(dl) < GATE, np.cos(np.pi / 2 * np.clip(dl / GATE, -1, 1)) ** 2, 0) * (c1 + c2) / 2 / np.sqrt(r1 * r2 * (r1 + r2))))
        for j, fq in enumerate(ft):
            k = 2 * np.pi * fq / C0; M = [w * np.exp(-1j * k * dl) * h[j] * np.sqrt(k) for dl, w in G]; M = np.concatenate([M[0]] + [x @ B for x in M[1:]], 1); A += wt * M.conj().T @ M; b += wt * M.conj().T @ Y[:, j]
    lam = damp * np.trace(A[:n, :n]).real / n; R = np.full(N, lam); R[n:] = lam * .1; g = np.linalg.solve(A + np.diag(R), b); return g[:n]


def tile_wall(tx, rx, z, f, d, a, b, holes, top=3.3):
    """Echo of a wall by adding 2.5 cm tiles in 3D. holes: (from, to, upper edge, strength left)."""
    y = np.arange(a, b, .025) + .0125; h = np.arange(0, top, .025) + .0125; S = np.ones((len(y), len(h)))
    for p, q, t, s in holes: S[(y > p) & (y < q)] = np.where(h < t, s, 1)
    k = 2 * np.pi * f / C0; out = np.zeros((len(tx), len(f)), complex); Lb = np.arange(1.5 * d, 4 * d + 8, .004)
    for i in range(len(tx)):
        n = np.abs(y - (tx[i] + rx[i]) / 2) < 3.5; r1 = np.sqrt((y[n, None] - tx[i]) ** 2 + (h - z) ** 2 + d * d); r2 = np.sqrt((y[n, None] - rx[i]) ** 2 + (h - z) ** 2 + d * d); w = S[n] * (d / r1 + d / r2) / 2 / (r1 * r2); w = w * (np.cos(np.pi / 2 * np.clip(np.abs(y[n] - (tx[i] + rx[i]) / 2) / 3.5, 0, 1)) ** 2)[:, None]
        q = np.histogram((r1 + r2).ravel(), bins=Lb, weights=w.ravel())[0]; j = np.flatnonzero(q); out[i] = (np.exp(-1j * np.outer(k, Lb[j] + .002)) @ q[j]) * 1j * k * 6.25e-4
    return out


if __name__ == "__main__" and sys.argv[1:] == ["test"]:
    f = np.linspace(1.6e9, 4.8e9, 401)[::4]; P = np.array([(a, b) for a in np.arange(0, 8.01, .4) for b in np.arange(.025, 8, .05) if abs(a - b) <= .45]); rng = np.random.default_rng(0); u = np.arange(.05, 8, CELL)
    for d in (5., 9.):
        r = {}
        for z in (.35, .65, 2., 3.05):
            H = tile_wall(P[:, 0], P[:, 1], z, f, d, 0, 8, [(2., 3.1, 2.1, 0.), (5., 6.1, 2.1, .56)]); s = np.sqrt((np.abs(H) ** 2).mean()); H = H + s * .3 * (rng.normal(size=H.shape) + 1j * rng.normal(size=H.shape)) / 2 ** .5; g, ex = solve(H, P[:, 0], P[:, 1], f, d, u); r[z] = 20 * np.log10(np.abs(g)); m = lambda a, b: np.median(r[z][(u > a) & (u < b)]); w = np.median(np.r_[r[z][(u > .8) & (u < 1.8)], r[z][(u > 3.4) & (u < 4.8)]]); print(f"antennas {d} m from the wall, height {z}: hole {m(2.15, 2.95) - w:.1f} dB, door leaf {m(5.15, 5.95) - w:.1f} dB (true -5.0), solid scatter {np.std(r[z][(u > 3.4) & (u < 4.8)]):.1f} dB, explained {ex:.2f}", flush=True)

LAYERS = tuple(o for o in np.arange(-.45, .451, .1).round(2) if abs(o) > .1)
if __name__ == "__main__" and sys.argv[1:] == ["joint"]:                 # wall 8 m away with a hole and a leaf, a false line 0.25 m behind it that is 20 dB stronger, noise as strong as the wall's echo
    f = np.linspace(1.6e9, 4.8e9, 401)[::4]; P = np.array([(a, b) for a in np.arange(0, 8.01, .4) for b in np.arange(.025, 8, .05) if abs(a - b) <= .45]); u = np.arange(.05, 8, CELL); rng = np.random.default_rng(0); R = []; one = []
    for z in (.35, .65, 1.5, 1.8):
        H = tile_wall(P[:, 0], P[:, 1], z, f, 8., 0, 8, [(2., 3.1, 2.1, 0.), (5., 6.1, 2.1, .56)]); s = np.sqrt((np.abs(H) ** 2).mean()); H = H + 10 * np.exp(2j * np.pi * rng.random()) * tile_wall(P[:, 0], P[:, 1], z, f, 8.25, 0, 8, []) + s * (rng.normal(size=H.shape) + 1j * rng.normal(size=H.shape)) / 2 ** .5; R.append((H, P[:, 0], P[:, 1], f, np.zeros(len(P))))
    for n, g in (("one height, no layers", solve(*R[0][:4], 8., u)[0]), ("four heights, no layers", joint(R, 8., u)), ("one height, layers", joint(R[:1], 8., u, layers=LAYERS)), ("four heights, layers", joint(R, 8., u, layers=LAYERS))):
        r = 20 * np.log10(np.abs(g)); w = np.median(np.r_[r[(u > .8) & (u < 1.8)], r[(u > 3.4) & (u < 4.8)]]); m = lambda a, b: np.median(r[(u > a) & (u < b)]) - w; print(f"{n}: hole {m(2.15, 2.95):.1f} dB, leaf {m(5.15, 5.95):.1f} dB (true -5.0), scatter {np.std(r[(u > 3.4) & (u < 4.8)]):.1f} dB", flush=True)
