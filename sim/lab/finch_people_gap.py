"""Finch: Seal/Claude link sum against Owl's traced run, step by step, sitting person, 2.8 m pole, 25 mW, 120 s. Calculated from saved traced paths.
Usage: python finch_people_gap.py <folder with slim_G501.npz> <Owl's pix.npz>"""
import sys, numpy as np
sys.path.insert(0, "sim/lab"); import wolf_people_far as W
L = lambda x: 10 * np.log10(x)
S, B = W.load(f"{sys.argv[1]}/slim_G501.npz"), W.patterns(); P = S["P"]; n = W.n
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / .025)
pix = np.load(sys.argv[2]); ROW = int(sys.argv[3]) if len(sys.argv) > 3 else 0      # 0: 2.8 m pole, 1: 6 m
rng = np.random.default_rng([11, 1]); bodies = [(W.body(rng, "sitting"), s) for d in range(3) for s in range(len(P))]     # Owl's sitters
R = dict(pix=[], full=[], stat=[], free=[], db=[], r=[])
for i, (b, spot) in enumerate(bodies):
    c = pix[f"sitting_{i // len(P)}_{spot}"]                       # [stop, row, K]
    for k, st in enumerate((1, 4, 7, 10)):
        e = W.echo(S, st, spot, b, B)[:, ROW]                        # [K, pair, tone]
        am2 = (10 ** (-14 / 20) * np.sqrt(4 * np.pi) * W.F / W.C0 * 10 ** (b["db"] / 20)) ** 2
        A = S["ant"][st][8 * ROW:8 * ROW + 8]; r = np.linalg.norm(A - np.r_[P[spot], 1.0], axis=1)
        g2 = 10 ** .8 * (W.C0 / W.F[None] / (4 * np.pi * r[:, None])) ** 2                                              # one way, free space, 8 dBi as traced
        free = np.mean([g2[i_] * g2[j] for i_ in W.TX for j in W.RX], 0) * am2
        # still echo through the walls (no movement)
        k0 = (st * 2 * len(P) + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16])); ant = S["I"][sl, 1]; wf = (W.F - 2.4e9) / .2e9
        a = S["a"][sl][:, None] * np.exp(-2j * np.pi * S["tau"][sl][:, None] * (W.F - W.FC)) * (S["fac"][sl][:, :1] * (1 - wf) + S["fac"][sl][:, 1:] * wf) * (W.FC / W.F)
        G = np.array([a[ant == j + 8 * ROW].sum(0) for j in range(8)])
        still = np.mean([np.abs(G[i_] * G[j]) ** 2 for i_ in W.TX for j in W.RX], 0) * am2
        R["free"].append(free.mean()); R["stat"].append(still.mean()); R["db"].append(b["db"]); R["r"].append(r.mean())
        R["full"].append(L((np.abs(e) ** 2).sum() / noise ** 2 + 1e-30)); R["pix"].append(L((np.abs(c[k, ROW] / noise) ** 2).sum() + 1e-30))
X = {k: np.array(v).reshape(-1, 4) for k, v in R.items()}                    # [body, stop]
med = np.median
print("sitters", len(X["pix"]), "| body dBsm median", round(med(X["db"]), 1), "| distance m", round(med(X["r"]), 1), "| paths missing", int((X["stat"] == 0).sum()))
ok = X["stat"] > 0
wall = L(X["free"][ok] / X["stat"][ok]); print("walls, two way, traced (free space over traced) dB: median %.1f, 1 in 4 under %.1f, 3 in 4 under %.1f" % (med(wall), np.quantile(wall, .25), np.quantile(wall, .75)))
move = X["full"][ok] - L(X["stat"][ok] * 208 * 4 / noise ** 2); print("moving part against still echo dB: median %.1f" % med(move))
comb = X["full"] - X["pix"]; print("lost by Owl's one-cell combining dB: median %.1f" % med(comb[ok]))
for name in ("full", "pix"): print(name, "over noise dB: all sides median %.1f | best of 4 sides median %.1f, mean share over 15 dB %.2f" % (med(X[name]), med(X[name].max(1)), (X[name].max(1) > 15).mean()))
# step by step: the side that sees each sitter best, and the side the sitter is next to (front spots: front stop, back spots: back stop)
XX = {k: 10 ** (v / 10) if k in ("full", "pix") else v for k, v in X.items()}
best = X["full"].argmax(1); near = np.where(P[[s for _, s in bodies], 1] < P[:, 1].mean(), 0, 1)
for name, k in (("best side", best), ("side next to him", near)):
    g = lambda key: X[key][np.arange(len(k)), k]
    nowall = L(g("free") * 208 * 4 / noise ** 2); wl = L(g("free") / g("stat")); mv = g("full") - L(g("stat") * 208 * 4 / noise ** 2); cm = g("full") - g("pix")
    print(f"{name}: no walls {med(nowall):.1f} | walls {med(wl):.1f} | moving part {med(mv):.1f} | after walls and motion {med(g('full')):.1f} | combining {med(cm):.1f} | left {med(g('pix')):.1f} | stops picked {np.bincount(k, minlength=4).tolist()}")
claude = 14 + 8 + 20 * np.log10(.122) + L(.3) - 30 * np.log10(4 * np.pi) - 40 * np.log10(27.1); nz = -174 - L(120) + 10
print(f"Seal/Claude: echo without walls and breathing {claude:.1f} dBm, noise {nz:.1f}: {claude - nz:.1f} | -25 walls | -5 | -15 | -12 = {claude - nz - 57:.1f}")
