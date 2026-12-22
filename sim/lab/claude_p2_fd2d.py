"""P2: where does the leftover echo at 2.6 m come from? Seen from above (x along the wall, y away from it), two dimensions, same walls, same absorbing curtain, same pair of antennas as claude_p2_fdtd3d.py. No height, no ground. Simulated.
Usage: python sim/lab/claude_p2_fd2d.py [words in the name of a case]    prints the yard echo (with yard wall minus without) by depth for changes made one at a time."""
import sys, numpy as np
C0 = 299792458.; E0 = 8.8541878e-12; M0 = 4e-7 * np.pi; H = .0107; DT = .6 * H / C0; F0 = 2.4e9; TW = .42e-9; SP = 12
def run(yard, W, a=1., g=2.08, half=1.7, yt=.2, ye=4., he=4., ht=.2):
    Y0 = -(g + yt + .15); nx = int(2 * half / H) + 2 * SP; ny = int((.7 - Y0) / H) + 2 * SP; x = (np.arange(nx) - nx // 2) * H; y = (np.arange(ny) - SP) * H + Y0
    e = np.ones((nx, ny)); s = np.zeros((nx, ny)); m = (y >= 0) & (y < ht); e[:, m] = he; s[:, m] = .03
    if yard: m = (y <= -g) & (y > -g - yt); e[:, m] = ye; s[:, m] = .03
    if W:
        i = np.abs(x) <= W / 2; v = -y - a - .08; m = (v >= 0) & (v < .1); s[np.ix_(i, m)] = (.3 * (v[m] / .1) ** 2)[None]; s[np.ix_(i, (v >= .1) & (v < .1 + 2.1 * H))] = 1e5
    r = (np.arange(SP, 0, -1) / SP) ** 3 * 4 * E0 * C0 / (H * SP); d = np.zeros((nx, ny))
    q = np.zeros(nx); q[:SP] = r; q[-SP:] = r[::-1]; d = np.maximum(d, q[:, None]); q = np.zeros(ny); q[:SP] = r; q[-SP:] = r[::-1]; d = np.maximum(d, q[None])
    L = s * DT / (2 * e * E0) + d * DT / (2 * E0); ca, cb = (1 - L) / (1 + L), DT / (E0 * e * H) / (1 + L); M = d * DT / (2 * E0); da, db = (1 - M) / (1 + M), DT / (M0 * H) / (1 + M)
    E = np.zeros((nx, ny)); Hx = np.zeros((nx, ny)); Hy = np.zeros((nx, ny)); i0, j0 = nx // 2, int(np.abs(y + a).argmin()); i1 = i0 + max(1, round(.1 / H)); mb = 2; lag = mb * H / C0; t0 = 3.6 * TW
    n = int((2 * (a + g) + 2.6) / C0 / DT); out = np.zeros((n, 2)); p = lambda t: np.exp(-(t / TW) ** 2) * np.sin(2 * np.pi * F0 * t)
    for k in range(n):
        Hx[:, :-1] = da[:, :-1] * Hx[:, :-1] - db[:, :-1] * (E[:, 1:] - E[:, :-1]); Hy[:-1] = da[:-1] * Hy[:-1] + db[:-1] * (E[1:] - E[:-1])
        E[1:, 1:] = ca[1:, 1:] * E[1:, 1:] + cb[1:, 1:] * ((Hy[1:, 1:] - Hy[:-1, 1:]) - (Hx[1:, 1:] - Hx[1:, :-1])); t = k * DT - t0; E[i0, j0] += p(t); E[i0, j0 - mb] -= p(t - lag); out[k] = E[i1, j0], E[i1, j0 - mb]
    T = np.arange(n) * DT; o = out[:, 0] - np.interp(T - lag, T, out[:, 1], left=0.); return (T - t0) * C0 / 2 - a, o
def an(y): n = len(y); w = np.zeros(n); w[0] = 1; w[1:(n + 1) // 2] = 2; return np.abs(np.fft.ifft(np.fft.fft(y) * w))
if __name__ == "__main__":
    for name, W, kw in (("no curtain", 0, {}), ("curtain 1.2 m", 1.2, {}), ("curtain 2.0 m", 2., {}), ("curtain 1.2, wider scene", 1.2, dict(half=2.6)), ("curtain 1.2, yard wall 0.3 m thick", 1.2, dict(yt=.3)), ("curtain 1.2, antennas 0.8 m out", 1.2, dict(a=.8)), ("curtain 1.2, yard wall at 2.5 m", 1.2, dict(g=2.5))):
        if sys.argv[1:] and not any(q in name for q in sys.argv[1:]): continue
        z, y1 = run(True, W, **kw); _, y0 = run(False, W, **kw); o = an(y0)[np.abs(z) < .15].max(); e = 20 * np.log10(an(y1 - y0) / o + 1e-9)
        print(f"{name:36}", " ".join(f"{q:.1f}:{e[(z >= q) & (z < q + .1)].max():.0f}" for q in np.arange(1.9, 3.35, .1) if ((z >= q) & (z < q + .1)).any()), flush=True)
