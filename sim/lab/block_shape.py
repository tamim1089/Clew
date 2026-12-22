"""Reflection and transmission of the simulator's block wall and of a hollow block with cavities, straight on, field upright (along the webs), also at an angle in the horizontal plane, 1.6 to 4.8 GHz, in the four band parts of scan_small.py. CALCULATED, no measurement.
Hollow block: layers; the middle layer is a grating (web, cavity, web ...) solved in full by a Fourier expansion (many plane waves), because the webs stand 13 to 20 cm apart, more than a wavelength. Only the straight beam (order 0) is returned."""
import numpy as np
C0, E0 = 299792458.0, 8.8541878128e-12; F = np.linspace(1.6e9, 4.8e9, 401); ED = np.array([1.6, 2.4, 3.2, 4.0, 4.8]) * 1e9; N = 12


def layers(L, f, period=.2, angle=0., full=False, N=N):
    """L: list of (thickness, [(share of the period, complex eps), ...]). Returns r0, t0. Scattering matrices, field along the webs."""
    k0 = 2 * np.pi * f / C0; m = np.arange(-N, N + 1); K = 2 * np.pi * m / period + k0 * np.sin(np.radians(angle)); I = np.eye(len(m)); kz = np.sqrt(k0 ** 2 - K ** 2 + 0j); kz = np.where(kz.imag < 0, -kz, kz); V0 = np.diag(kz / k0)
    S = [0 * I, I + 0j, I + 0j, 0 * I]                                 # r left, t back, t forward, r right
    def star(A, B): X = np.linalg.solve(I - A[3] @ B[0], np.c_[A[2], A[3] @ B[1]]); n = len(I); Y = B[0] @ X[:, :n]; return [A[0] + A[1] @ Y, A[1] @ (B[1] + B[0] @ X[:, n:]), B[2] @ X[:, :n], B[3] + B[2] @ X[:, n:]]
    for t, cells in L:
        d = np.arange(-2 * N, 2 * N + 1); c = np.zeros(len(d), complex); a = 0.
        for w, e in cells: c += e * w * np.sinc(d * w) * np.exp(-2j * np.pi * d * (a + w / 2)); a += w
        E = c[(m[:, None] - m[None]) + 2 * N]; q2, W = np.linalg.eig(E - np.diag((K / k0) ** 2)); q = np.sqrt(q2 + 0j); q = np.where(q.imag < 0, -q, q); V = W * q; X = np.diag(np.exp(1j * k0 * q * t))      # time exp(-i w t): eps = e' + i e''
        A = np.linalg.solve(W, I) + np.linalg.solve(V, V0); B = np.linalg.solve(W, I) - np.linalg.solve(V, V0); Ai = np.linalg.inv(A); M = X @ B @ Ai @ X @ B; D = np.linalg.inv(A - M); r = D @ (X @ B @ Ai @ X @ A - B); tr = D @ X @ (A - B @ Ai @ B); S = star(S, [r, tr, tr, r])
    if full: u = np.maximum(kz.real, 0) / kz[N].real; return S[0][N, N], S[2][N, N], float((u * abs(S[0][:, N]) ** 2).sum()), float((u * abs(S[2][:, N]) ** 2).sum())      # with the energy sent back and through in all directions
    return S[0][N, N], S[2][N, N]


def eps(e, tan=None, sig=None): return lambda f: e * (1 + 1j * tan) if sig is None else e + 1j * sig / (2 * np.pi * f * E0)
def curve(L, period=.2): v = np.array([layers([(t, [(w, e(f)) for w, e in c]) for t, c in L], f, period) for f in F]); return v[:, 0], v[:, 1]
def parts(v):
    """Strength in the four band parts, dB (power mean with the window of scan_small.py)"""
    out = []
    for a, b in zip(ED[:-1], ED[1:]): k = (F >= a) & (F < b + 1); w = np.hanning(k.sum() + 2)[1:-1] ** 2; out.append(10 * np.log10((w * abs(v[k]) ** 2).sum() / w.sum()))
    return np.array(out)
def peaks(v, reach=.2):
    """The same, but as colour2.py reads it: each band part is turned into depth, strongest value within +-reach m"""
    d = np.arange(-reach, reach + .001, .01); out = []; v = v.conj()                      # exp(+i k d) in here, exp(-j 2 k d) there
    for a, b in zip(ED[:-1], ED[1:]): k = (F >= a) & (F < b + 1); w = np.hanning(k.sum() + 2)[1:-1]; out.append(20 * np.log10(abs(np.exp(4j * np.pi * np.outer(d, F[k]) / C0) @ (w * v[k])).max() / w.sum()))
    return np.array(out)
air = lambda f: 1 + 0j
def hollow(shell=.035, web=.035, period=.2, plaster=.015, c=eps(5., .03), p=eps(4., .02), t=.2):
    s = (shell, [(1., c)]); g = (t - 2 * shell, [(web / period, c), (1 - web / period, air)]); q = [(plaster, [(1., p)])] if plaster else []; return q + [s, g, s] + q
def tilt(p): return float(p @ np.array([1.5, .5, -.5, -1.5]) / 2.5)


if __name__ == "__main__":
    import seams
    e = eps(3.5, sig=.09); r, t = curve([(.2, [(1., e)])]); ref = np.array([seams.reflection(3.5, .09, .2, f) for f in F]); print("check against the simulator's slab formula, largest difference", f"{abs(abs(r) - abs(ref)).max():.1e}"); q = layers(hollow(c=lambda f: 5 + 0j, p=lambda f: 4 + 0j) and [(.035, [(1., 5.)]), (.13, [(.175, 5.), (.825, 1.)]), (.035, [(1., 5.)])], .7e9); print("no loss, one beam only (0.7 GHz): R + T =", round(abs(q[0]) ** 2 + abs(q[1]) ** 2, 6))
    sl = lambda e0, s, d=.268: (lambda f: e0 + 1j * s * (f / 3.2e9) ** d / (2 * np.pi * f * E0)); W = {"simulator, outer wall": [(.2, [(1., sl(3.5 * .91, .117))])], "simulator, garden wall": [(.2, [(1., sl(3.5 * 1.04, .0907))])]}; P = {}
    for n, k, per in (("hollow, plaster both sides", {}, .2), ("hollow, bare", dict(plaster=0), .2), ("hollow, shells 30 mm", dict(shell=.03), .2), ("hollow, shells 45 mm", dict(shell=.045), .2), ("hollow, webs 13 cm apart", dict(period=.133), .133), ("hollow, eps 4", dict(c=eps(4., .03)), .2), ("hollow, eps 6.5 damp", dict(c=eps(6.5, .1), p=eps(6., .1)), .2), ("hollow, 15 cm, plaster", dict(t=.15), .2)): W[n] = hollow(**k); P[n] = per
    print(f"{'':28s} reflection dB in 1.6-2.4, 2.4-3.2, 3.2-4.0, 4.0-4.8 GHz | spread, tilt | through once dB | tilt | lowest and highest reflection at a single tone")
    for n, L in W.items(): r, t = curve(L, P.get(n, .2)); a, b = parts(r), parts(t); c = peaks(r); print(f"{n:28s} as the map reads it {np.round(c, 1)} spread {np.ptp(c):.1f} tilt {tilt(c):+.1f} | power {np.round(a, 1)} | {np.ptp(a):4.1f} {tilt(a):+5.1f} | {np.round(b, 1)} | {tilt(b):+5.1f} | {20 * np.log10(abs(r).min()):.0f} {20 * np.log10(abs(r).max()):.0f}", flush=True)
