"""P1: how far is each inner wall above the receiver noise of a 1 microwatt radar walked past once at 1.2 m/s? Calculated noise (budget of sim/oneside.py), simulated wall echoes, G502, yard distance.
n in the scan file is the summed triangle weight of the pairs behind a place. For a triangle the sum of squared weights is 2/3 of that when pairs are dense (approximation, about 1 dB)."""
import os, sys
os.environ.update(HARD="1", VILLA="G502"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, oneside as O
D = "results/oneside/around/profile_shell/"; Dp = V.OUT["depth"]; F = np.linspace(1.6e9, 4.8e9, 401); ED = np.array([1.6, 2.4, 3.2, 4.0, 4.8]) * 1e9
f = lambda t, k: t * (np.sqrt(V.HB_EPS * V.EPSF.get(k, 1.)) - 1); dO, dI = f(V.EXT_T, "out"), f(.1, "in")
wb2 = [(np.hanning(((F >= a) & (F < b + 1)).sum() + 2)[1:-1] ** 2).sum() for a, b in zip(ED[:-1], ED[1:])]
near = lambda a, U, m: np.any([(a > u[0] - m) & (a < u[1] + m) for u in U] + [np.zeros(len(a), bool)], 0); allv = []
for s in ("west", "east", "back", "front"):
    R, X = np.load(D + f"REAL_hollow_G502_{s}.npz"), np.load(D + f"SHELL_fair_hollow_G502_{s}.npz"); x, d, n = R["x"], R["d"], R["n"]; dens = np.median(n[:, 5:-5].sum(0)) / .1
    t_pair = 128 / 8 / 1.2 / dens; sig2 = O.KT * 10 ** (O.NF_DB / 10) / (t_pair / 401 * O.P_INST * O.G_RX); N = np.mean([sig2 * 2 / 3 * n * b for b in wb2], 0).mean(0)
    p0 = np.nanmedian(np.mean(np.abs(R["S"]) ** 2, (0, 3))[:, np.abs(d) < .25].max(1)); A = np.mean(np.abs(R["S"] - X["S"]) ** 2, (0, 3)); ax = "x" if s in ("back", "front") else "y"; L = 15. if ax == "x" else Dp
    place = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[s]; W = [(w, place(w["at"])) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; P = np.array([p for w, p in W])
    H = np.array([(x > w["a"]) & (x < w["b"]) & ~near(x, w["doors"], 0) & (x > .5) & (x < L - .5) for w, p in W]); at = P[:, None] + dO + dI * np.array([(H & (P[:, None] < p - .02)).sum(0) for p in P])
    print(f"== {s}: {dens:.0f} pairs per metre, noise {10 * np.log10(np.median(N) / p0):.0f} dB under the outer wall's echo")
    for k, (w, p) in enumerate(W):
        i = np.flatnonzero(H[k]); v = np.array([10 * np.log10(A[q][np.abs(d - at[k, q]) <= .12].max() / N[q]) for q in i]); allv += [(w["name"], round(x[q], 1), s, a) for q, a in zip(i, v)]
        if len(i) > 2: print(f"   {w['name']:12s} {p:5.2f} m deep: {np.median(v):+4.0f} dB over the noise, share over +10 dB {np.mean(v > 10):.2f}")
B = {}
for a, q, s, v in allv: B.setdefault((a, q), []).append(v)
print(f"best side: share of wall places over +10 dB {np.mean([max(v) > 10 for v in B.values()]):.2f}, over +20 dB {np.mean([max(v) > 20 for v in B.values()]):.2f}, {len(B)} places")
