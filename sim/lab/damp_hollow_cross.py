"""Hard test of damp_hollow.py: the reader learns on one kind of damp and reads another. Kinds: loss = water only adds loss; eps = it also raises the permittivity; face = only the outer shell and outer render are damp (rain), with raised permittivity. Echo error -30 dB, strength per tone. Calculated."""
import sys; sys.argv = [sys.argv[0]]
from damp_hollow import *
def wall2(r, kind):
    u = lambda k: float(r.uniform(*R[k])); x = r.uniform(0, .2) if r.random() < .6 else 0.; e, l, pe = u("eps"), u("loss"), u("plaster_eps"); s, sr, per, pl = u("shell20"), u("share"), u("period20"), u("plaster"); w = (sr - 2 * s / .2) / (1 - 2 * s / .2) * per; up = 0. if kind == "loss" else 5.6
    c = lambda x: B.eps(e * (1 + up * x), l + x); p = lambda x: B.eps(pe * (1 + up * x), .03 + x); L = B.hollow(s, w, per, pl, c(x), p(x), .20)
    if kind == "face": D = B.hollow(s, w, per, pl, c(0.), p(0.), .20); L = L[:2] + D[2:]                     # render and outer shell wet, rest dry
    v = np.array([B.layers([(t, [(w, m(q)) for w, m in cc]) for t, cc in L], q, per, 0., N=4)[:2] for q in f]); return x, v[:, 0], v[:, 1]
def ker(A, b, C, s=3, l=.03): m, sd = A.mean(0), A.std(0) + 1e-9; A, C = (A - m) / sd, (C - m) / sd; D = lambda P, Q: ((P[:, None] - Q[None]) ** 2).mean(-1); return b.mean() + np.exp(-D(C, A) / 2 / s ** 2) @ np.linalg.solve(np.exp(-D(A, A) / 2 / s ** 2) + l * np.eye(len(A)), b - b.mean())
d = {}
for i, k in enumerate(("loss", "eps", "face")):
    r = np.random.default_rng(20 + i); q = [wall2(r, k) for _ in range(160)]; E = np.array([a[1] for a in q]); m = np.random.default_rng(i); Nn = np.array([sum((m.normal() + 1j * m.normal()) * np.exp(-4j * np.pi * f * a / C0) for a in m.uniform(-.1, .5, 12)) for _ in E]); Nn *= 10 ** (-1.5) * np.sqrt((np.abs(E) ** 2).mean() / (np.abs(Nn) ** 2).mean())
    d[k] = (20 * np.log10(np.abs(E + Nn) + 1e-3), -10 * np.log10((np.abs(np.array([a[2] for a in q])) ** 2).mean(1)), np.array([a[0] for a in q])); y, x = d[k][1:]; print(f"{k}: loss {y.min():.0f} to {y.max():.0f} dB, dry {np.median(y[x == 0]):.1f}, damp {np.median(y[x > 0]):.1f}", flush=True)
for a in (("loss",), ("eps",), ("face",), ("loss", "eps", "face")):
    for b in d:
        h = np.arange(160) % 2 == 0; X = np.concatenate([d[k][0][h] for k in a]); Y = np.concatenate([d[k][1][h] for k in a]); p = ker(X, Y, d[b][0][~h]); y = d[b][1][~h]; print(f"  learned on {'+'.join(a):14s} read on {b:5s}: miss middle {np.median(abs(p - y)):.1f}, one in ten {np.percentile(abs(p - y), 90):.1f} dB; guessing misses {np.median(abs(y - Y.mean())):.1f}; walls over 13 dB called over 13: {np.mean(p[y > 13] > 13):.2f} of {(y > 13).sum()}, walls under 13 called over: {np.mean(p[y <= 13] > 13):.2f} of {(y <= 13).sum()}", flush=True)
