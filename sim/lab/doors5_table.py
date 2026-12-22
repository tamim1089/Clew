"""Would an antenna row level with a table board (0.42 or 0.74 m) see its 4 to 5 cm edge? Calculated against the wall echo and the picture's own surroundings and noise. Modelled and simulated.
A strip of height h facing the antennas sends back |integral over h of exp(j k z^2 / d)| / sqrt(lambda d / 2) of what an endless mirror does (Fresnel zone; both antennas at the strip's height). For vertical waves and h under half a wavelength this is optimistic."""
import os, sys, glob, json
import numpy as np
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G41")
import oneside as O, doors5_vol as V5, doors5_ceiling as C
f = np.linspace(1.6e9, 4.8e9, 41); lam = 299792458.0 / f; g = lambda e: abs((1 - np.sqrt(e)) / (1 + np.sqrt(e))); db = lambda q: 20 * np.log10(q); wood, wall = db(g(1.99)), db(g(3.5)); print(f"front face echo: wood {wood:.1f} dB, block wall {wall:.1f} dB, difference {wood - wall:.1f} dB")
for h in (.04, .05):
    z = np.linspace(-h / 2, h / 2, 101)
    for d in (3., 5., 8., 11.): q = np.abs(np.array([np.trapezoid(np.exp(1j * 2 * np.pi / l * z ** 2 / d), z) for l in lam])) / np.sqrt(lam * d / 2); r = db(np.sqrt(np.mean(q ** 2))); print(f"board {h * 100:.0f} cm, {d:.0f} m from the antennas: strip against endless mirror {r:.1f} dB, board edge against a wall at the same place {r + wood - wall:.1f} dB")
# what the pictures give at foot height: wall (away from doors), surroundings, noise alone
x = np.arange(-1.5, 13.5, .4); r = np.arange(-1.475, 13.5, .05); P = [(a, b) for a in x for b in r if abs(a - b) <= .45]; tx = np.array([[a, -1.8, .5] for a, b in P]); rx = np.array([[b, -1.8, .5] for a, b in P]); F = np.linspace(1.6e9, 4.8e9, 401)
N = V5.image(O.add_noise(np.zeros((len(P), 401), np.complex64), F, O.t_eq(tx, np.ones(len(P), bool)), np.random.default_rng(0))[0], tx, rx, F, 6.0, 12.0)[1]; n = lambda d: db(np.median(N[60:, int(d / .04)])); W, B, K = [], [], []
for p in sorted(glob.glob(sys.argv[1] + "/G*.npz"))[::2]:
    V = C.Villa(p)
    for s in C.SIDES:
        far = V.size(s)[0]; u = np.arange(.025, far, .05)
        for d, a, b, ds in V.walls(s):
            if not 1 < d < 11: continue
            ok = (u > a + .4) & (u < b - .4) & (u > 1) & (u < far - 1) & ~np.any([(u > p - .3) & (u < q + .3) for p, q, _ in ds] or [np.zeros(len(u), bool)], 0)
            if ok.sum() < 10: continue
            W.append(np.median(V.line(s, d, u)[:3][:, ok])); B.append(np.median([np.median(V.line(s, d + e, u)[:3][:, ok]) for e in (-.6, -.4, .4, .6)])); K.append(d)
W, B, K = map(np.array, (W, B, K))
for lo, hi in ((1, 4), (4, 7), (7, 11)): m = (K > lo) & (K < hi); print(f"depth {lo} to {hi} m, {m.sum()} wall views: wall {np.median(W[m]):.0f}, surroundings {np.median(B[m]):.0f}, noise alone {n((lo + hi) / 2):.0f} dB; wall over surroundings {np.median(W[m] - B[m]):.0f} (90 % point {np.percentile(W[m] - B[m], 90):.0f}) dB")
