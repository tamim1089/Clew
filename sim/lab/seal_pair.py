"""Seal: can a street unit and a side unit work as send and listen pair? Person echo from Wolf's traced one-way paths (simulated; rays not converged, about 5 dB uncertain),
direct signal between the units by free space (calculated). Argument: folder holding slim_G501.npz, slim_G503.npz."""
import sys, numpy as np
c = 299792458.; FC = 3.2e9; F = 2.44e9
R = {}; lengths = []; clear = []
faces = np.array([[np.cos(a), np.sin(a), 0] for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
for v in ("G501", "G503"):
    Z = np.load(f"{sys.argv[1]}/slim_{v}.npz"); I = Z["I"].astype(int); A = Z["ant"]; P = Z["P"]; u = Z["u"].astype(float); u /= np.linalg.norm(u, axis=1)[:, None]
    w = (F - 2.4e9) / .2e9; a = Z["a"] * np.exp(-2j * np.pi * Z["tau"].astype(complex) * (F - FC)) * (Z["fac"][:, 0] * (1 - w) + Z["fac"][:, 1] * w) * (FC / F)
    br = .2 + .8 * np.maximum(u @ faces.T, 0)                       # [path, facing]
    nP = len(P); G = np.zeros((12, 16, nP), complex); M = np.zeros((12, 16, nP, 8), complex); tor = I[:, 2] < nP          # torso points
    key = (I[tor, 0], I[tor, 1], I[tor, 2]); np.add.at(G, key, a[tor]); np.add.at(M, key, a[tor][:, None] * br[tor])
    front, west, east = (0, 1, 2), (6, 7, 8), (9, 10, 11)
    for row, name in ((0, "2.8 m"), (1, "6 m")):
        ant = np.arange(8) + 8 * row
        def echo(s, r):          # breathing part of the echo: one leg's chest motion plus the other's, mean power over 4 tx x 4 rx antennas and 8 facings
            t, q = ant[[0, 2, 5, 7]], ant[[1, 3, 4, 6]]
            e = M[s][t][:, None] * G[r][q][None, :, :, None] + G[s][t][:, None, :, None] * M[r][q][None]
            return np.mean(np.abs(e) ** 2, axis=(0, 1, 3))
        for i in range(3):
            for side in (west, east):
                for j in range(3):
                    s, r = front[i], side[j]; mono = echo(s, s); bi = echo(s, r); ok = (mono > 0) & (bi > 0)
                    R.setdefault(name, []).extend(10 * np.log10(bi[ok] / mono[ok])); R.setdefault(name + " none", []).extend((bi == 0) & (mono > 0))
    D = P[:, 1].max() + .8
    for i in (0, 1, 2):
        for j in (6, 7, 8):
            p, q = A[i][:, :2].mean(0), A[j][:, :2].mean(0); lengths.append(np.linalg.norm(p - q))
            t = np.linspace(0, 1, 2000)[:, None]; s = p + t * (q - p); clear.append(not np.any((s[:, 0] > 0) & (s[:, 0] < 15) & (s[:, 1] > 0) & (s[:, 1] < D)))
for name in ("2.8 m", "6 m"):
    x = np.array(R[name]); print(f"{name}: slanted pair against street unit alone, person echo: middle {np.median(x):+.1f} dB, 9 in 10 above {np.quantile(x, .1):+.1f} dB, {100*np.mean(R[name+' none']):.0f}% of cases have no slanted path (n={len(x)})")
d = float(np.median(lengths)); fs = 20 * np.log10(4 * np.pi * d * F / c)
print(f"direct line {min(lengths):.0f} to {max(lengths):.0f} m, clear of the house in {sum(clear)} of {len(clear)} pairs; free space {fs:.0f} dB at {d:.0f} m")
direct = 14 - 20 - fs + 9; noise = -174 + 8 + 10 * np.log10(23 / 10)
print(f"direct at the listener: {direct:.0f} dBm (14 dBm e.i.r.p., sender 20 dB down 45 degrees off, assumed, 9 dBi listening antenna); noise per tone in 10 s {noise:.0f} dBm; ratio {direct - noise:.0f} dB")
