"""Remove from a raw scan what the garden wall and the neighbour's house send back into our house (simulated data).
Same shape as sea bed multiples (Kostov et al. 2015, 10.1190/tle34070760.1): every echo that leaves the house runs to a known flat wall behind the antennas and enters the house again,
so the recorded data themselves, sent once more over that known way, predict the false echoes. A short fitted filter takes up strength and centimetres of delay.
Three parts per wall behind the antennas, way there and back B = 2 (distance - antenna distance):
  copy    house echo * house echo, B longer                       (house, wall behind, house)
  ghost   house echo, B longer                                    (sent or heard through the back of the antenna)
  direct  an echo at B itself, the same all along the walk        (sent and heard through the back)
Known from outside: distances of garden wall and neighbour (tape), antenna distance. Nothing else is read from the villa.
Usage: python echo5.py <in.npz> <out.npz> <garden wall m> <neighbour m or 0>   or   auto <side>     prints the mean strength per own depth before and after"""
import sys, json, numpy as np
C0 = 299792458.0; CW = .20 * (3.5 ** .5 - 1); DL = .04; LG = np.arange(.4, 30, DL); XB = .10


def basis(f, off2, scale):
    """Sum over tones that focuses a flat echo of zero-offset way LG, for pairs whose antennas are sqrt(off2) apart."""
    return np.exp(2j * np.pi * np.outer(np.sqrt(LG ** 2 + off2), f) / C0) * scale


def fit(G, y, ridge, again=6):
    """Least absolute fit: spots with a large rest count less, so a real wall over less than half of the walk does not pull the strength of the copy."""
    u = np.ones(len(y))
    for _ in range(again):
        c = np.linalg.solve(G.conj().T @ (G * u[:, None]) + ridge * u.mean() * np.eye(G.shape[1]), G.conj().T @ (y * u)); r = np.abs(y - G @ c); u = 1 / np.maximum(r, np.median(r) + 1e-30)
    return c


def align(H, tx, rx, f, d, reach=.15):
    """Take out centimetre errors of the antenna positions: every pair is moved so that the outer wall's echo comes when a straight wall at the measured distance says. Returns H and the moves (m of way)."""
    zz = np.round(np.c_[tx[:, 2], rx[:, 2]], 2); w = np.hanning(len(f) + 2)[1:-1]; off = np.sqrt((2 * d) ** 2 + ((tx - rx) ** 2) @ np.ones(3) - (tx - rx)[:, 1] ** 2); t = np.arange(-reach, reach + 1e-9, .005); P = np.empty((len(H), len(t)))
    B = np.exp(2j * np.pi * np.outer(f, t) / C0)
    for a in range(0, len(H), 4000): b = slice(a, a + 4000); P[b] = np.abs((H[b] * w * np.exp(2j * np.pi * np.outer(off[b], f) / C0)) @ B)
    k = P.argmax(1).clip(1, len(t) - 2); i = np.arange(len(H)); l, m, r = P[i, k - 1], P[i, k], P[i, k + 1]; mv = t[k] + .005 * .5 * (l - r) / (l - 2 * m + r - 1e-30); top = m
    for key in np.unique(zz, axis=0): s = (zz == key).all(1); mv[s] -= np.median(mv[s]); mv[s & (top < .4 * np.median(top[s]))] = 0
    return H * np.exp(2j * np.pi * np.outer(mv, f) / C0), mv


def clean(H, tx, rx, f, walls, d, rounds=3, ridge=1e-3, report=None):
    """walls: list of (distance from the house, extra ways to try in m). Returns the cleaned H."""
    out = H.copy(); zz = np.round(np.c_[tx[:, 2], rx[:, 2]], 2); w = np.hanning(len(f) + 2)[1:-1]; E = np.exp(-2j * np.pi * np.outer(LG, f) / C0); band = DL * (f[1] - f[0]) / C0
    for key in np.unique(zz, axis=0):
        s = np.flatnonzero((zz == key).all(1)); mid = (tx[s, 0] + rx[s, 0]) / 2; off2 = np.round((tx[s] - rx[s]) ** 2 @ np.ones(3), 5); xb = np.round(mid / XB).astype(int); nx0 = xb.min(); xb = xb - nx0; n = xb.max() + 1
        V = np.zeros((n, len(LG)), complex); cnt = np.zeros(n)
        for o in np.unique(off2):
            k = off2 == o; T = (H[s[k]] * 1.0) @ basis(f, o, 1.0).T * np.sqrt(LG ** 2 + o); np.add.at(V, xb[k], T); np.add.at(cnt, xb[k], 1)
        V /= np.maximum(cnt, 1)[:, None]; Vf = V @ E * band; hot = LG > 2 * d + .5; ok = cnt > 0; pick = np.ix_(np.flatnonzero(ok)[::2], np.flatnonzero(hot)[::2])      # every second spot and depth is enough for the fit
        toL = lambda q: (q @ E.conj().T)                                      # tones to way
        def model(R, cf=None):
            cols = []
            for dist, extra in walls:
                B = 2 * (dist - d)
                for e in extra:
                    ph = np.exp(-2j * np.pi * f * (B + e) / C0); cols += [R * Vf * ph, Vf * ph]
                    
                    if B + e > 2 * d + .7: cols.append(np.zeros((n, len(f)), complex) + ph)
            return cols
        R = Vf
        for it in range(rounds):
            cols = model(R); G = np.stack([toL(c * w)[pick].ravel() for c in cols], 1); y = toL(Vf * w)[pick].ravel(); nrm = np.linalg.norm(G, axis=0) + 1e-30; G = G / nrm
            c = fit(G, y, ridge) / nrm; M = sum(q * a for q, a in zip(c, cols)); R = Vf - M
        ML = toL(M) * band * hot
        for o in np.unique(off2):
            k = off2 == o; r = np.sqrt(LG ** 2 + o); out[s[k]] -= ((ML[xb[k]] / r) @ np.exp(-2j * np.pi * np.outer(r, f) / C0)).astype(H.dtype)
        if report is not None:
            P = lambda q: 10 * np.log10((np.abs(toL(q * w)[ok]) ** 2).mean(0) + 1e-30); a, b = P(Vf), P(R); report.append((tuple(key), LG / 2 - d - CW, a - a.max(), b - a.max()))
    return out


def known(name):
    """Walls behind the antennas for a scan of G401 and up, from the outside sizes in V.OUT. Set VILLA and HARD=1. name: west, eastfoot, front (boom) ..."""
    sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..")); import villa as V
    s = next(q for q in ("west", "east", "back", "front", "boom", "pole") if name.startswith(q)); s = "front" if s in ("boom", "pole") else s; g = V.GAPS[s]
    return ways(g, V.OUT["neighbours"].get(s, {}).get("d", 0)) + [(-w["at"], [q for q in np.arange(-.08, .45, .04)]) for w in V.BEHIND if s == "front" and w["name"].startswith("behind") and -w["at"] < 11]


def ways(g, nb):
    t = [-.08, -.04, 0, .04, .08]; w = [(g, t)]
    return w + ([(nb, [q for q in np.arange(-.08, .45, .04)])] if nb else [])      # through the garden wall (0.35 m longer) or over it


if __name__ == "__main__":
    src, dst = sys.argv[1:3]; WL = known(sys.argv[4]) if sys.argv[3] == "auto" else ways(float(sys.argv[3]), float(sys.argv[4])); z = dict(np.load(src)); d = float(-np.median(z["tx"][:, 1])); rep = []
    e0 = float((np.abs(z["H"]) ** 2).sum()); H0 = z["H"]
    if __import__("os").environ.get("ALIGN", "1") == "1": H0, mv = align(H0, z["tx"].astype(float), z["rx"].astype(float), z["freqs"], d); print("pairs moved by (median, 95 %) mm:", *np.round(np.percentile(np.abs(mv) * 500, (50, 95)), 1))
    z["H"] = clean(H0, z["tx"].astype(float), z["rx"].astype(float), z["freqs"], WL, d, report=rep).astype(np.complex64); np.savez(dst, **z)
    print("energy kept", round(float((np.abs(z["H"]) ** 2).sum()) / e0, 4))
    a = np.mean([r[2] for r in rep], 0); b = np.mean([r[3] for r in rep], 0); y = rep[0][1]; print(json.dumps(dict(file=src.split("/")[-1], y=[round(float(q), 2) for q in y[(y > -1) & (y < 11)]], before=[round(float(q), 1) for q in a[(y > -1) & (y < 11)]], after=[round(float(q), 1) for q in b[(y > -1) & (y < 11)]])))
