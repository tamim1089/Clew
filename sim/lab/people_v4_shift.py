"""Can the paths of one traced antenna give those of its neighbours in the same row? Mirror point rule: for flat mirrors and flat walls the wave seems to come from one fixed point, at the path length along the first direction. Test on a place where all 16 antennas were traced. Simulated.
Usage: python people_v4_shift.py <smoke.npz>"""
import sys, numpy as np
Z = np.load(sys.argv[1]); C = 299792458.0; FC = 3.2e9; F = np.arange(1.6e9, 4.8e9 + 1, 8e6); ant = Z["ant"][0]; I = Z["I"]; nb = I[:, 2].max() + 1; key = I[:, 1].astype(int) * nb + I[:, 2]; o = np.argsort(key, kind="stable"); cut = np.searchsorted(key[o], np.arange(16 * nb + 1))
print("antennas (m)", ant[:8].round(2).tolist(), "bodies", nb)
def link(j, b): k = o[cut[j * nb + b]:cut[j * nb + b + 1]]; return Z["a"][k].astype(complex), Z["tau"][k], Z["verts"][k][:, 0].astype(float), Z["n"][k]
def H(a, t): return (a[:, None] * np.exp(-2j * np.pi * t[:, None] * (F - FC))).sum(0)
def move(r, j, a, t, v, rule):
    R = t.real * C; u = v - ant[r]; d = np.linalg.norm(u, axis=1); u /= d[:, None]
    if rule == "none": return a, t
    dl = np.linalg.norm(ant[r] + R[:, None] * u - ant[j], axis=1) - R if rule == "mirror" else np.linalg.norm(v - ant[j], axis=1) - d
    return a * np.exp(-2j * np.pi * FC * dl / C) * R / (R + dl), t + dl / C
T = {(j, b): link(j, b) for j in range(16) for b in range(nb)}; G = {k: H(*q[:2]) if len(q[0]) else None for k, q in T.items()}; db = lambda x: 10 * np.log10(x)
lv = {k: db((np.abs(g) ** 2).mean()) for k, g in G.items() if g is not None}; row = np.array([np.mean([lv[j, b] for j in range(16) if (j, b) in lv]) for b in range(nb)]); order = np.digitize(row, np.quantile(row, [1 / 3, 2 / 3]))
for rule in ("none", "first point", "mirror"):
    for reps in ([3], [1, 5], [0, 2, 5, 7]):
        e, c, w = [], [], []
        for z in (0, 8):
            for j in range(8):
                r = min(reps, key=lambda q: np.linalg.norm(ant[z + q] - ant[z + j]))
                if r == j: continue
                for b in range(nb):
                    if G[z + r, b] is None or G[z + j, b] is None: continue
                    h = H(*move(z + r, z + j, *T[z + r, b][:3], rule)); g = G[z + j, b]; e.append(db((np.abs(h) ** 2).mean() / (np.abs(g) ** 2).mean())); c.append(abs(np.vdot(h, g)) / np.linalg.norm(h) / np.linalg.norm(g)); w.append(order[b])
        e, c, w = map(np.array, (e, c, w)); print(f"{rule:12s} traced {len(reps)} of 8 | links {len(e)} | level error dB, 10 50 90 % {np.quantile(e, [.1, .5, .9]).round(2).tolist()} | likeness of the band (1 = equal), 10 50 % {np.quantile(c, [.1, .5]).round(3).tolist()} | middle likeness for weak, middle, strong bodies {[round(float(np.median(c[w == q])), 3) for q in range(3)]}", flush=True)
# what detection rests on: echo power of a body at this place, all pairs of both rows (senders 0 2 5 7, receivers 1 3 4 6)
P = {k: np.abs(g) ** 2 for k, g in G.items() if g is not None}; zero = np.zeros(len(F))
def echo(S, b): return sum((S.get((z + i, b), zero) * S.get((z + j, b), zero)).mean() for z in (0, 8) for i in (0, 2, 5, 7) for j in (1, 3, 4, 6))
full = np.array([echo(P, b) for b in range(nb)])
for reps in ([3], [1, 5], [0, 2, 5, 7]):
    S = {}
    for z in (0, 8):
        for j in range(8):
            r = min(reps, key=lambda q: np.linalg.norm(ant[z + q] - ant[z + j]))
            for b in range(nb):
                if G[z + r, b] is not None: S[z + j, b] = np.abs(H(*move(z + r, z + j, *T[z + r, b][:3], "mirror"))) ** 2
    d = db(np.array([echo(S, b) for b in range(nb)]) / full); n = nb // 2; print(f"echo of a body, traced {len(reps)} of 8: error dB 5 25 50 75 95 % {np.quantile(d, [.05, .25, .5, .75, .95]).round(1).tolist()} | chest points only {np.quantile(d[:n], [.05, .25, .5, .75, .95]).round(1).tolist()} | weakest third {np.quantile(d[full < np.quantile(full, 1 / 3)], [.05, .5, .95]).round(1).tolist()}")
