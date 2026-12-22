"""Heron: 6 dB on one side against a second radar on the opposite side. Calculated from heron_deaf.py's fitted echo model (simulated inputs).
Usage: slot.sh .venv/bin/python sim/lab/heron_side.py"""
src = open("sim/lab/heron_deaf.py").read().split("WALLS = {")[0]
exec(src)
for v in VIL:
    P = VIL[v]["places"]
    nrm = {0: (0, 1), 1: (0, -1)}
    for pair, (s1, s2) in {"front+back": ((0, 1), (0, -1)), "west+east": ((1, 0), (-1, 0))}.items():
        for post in ("standing", "sitting"):
            res = {k: [] for k in ("A", "A 6 dB", "B 6 dB", "A+B")}
            for fl in (0, 1):
                g = None
                pts = [(cx, cy) for cx in np.arange(.25, 15, .5) for cy in np.arange(.25, VIL[v]["D"], .5)]
                for pos in pts:
                    gg = geom(v, fl, pos, post, true_walls(v, fl))
                    e = 10 ** ((coef[POST.index(post)] + gg[:, 0] - coef[3] * gg[:, 1] - coef[4] * gg[:, 2]) / 10)
                    a = np.array([tuple(n) == s1 for _, n in P[fl]]); b = np.array([tuple(n) == s2 for _, n in P[fl]])
                    for k, s in (("A", e[a].sum()), ("A 6 dB", 4 * e[a].sum()), ("B 6 dB", 4 * e[b].sum()), ("A+B", e[a].sum() + e[b].sum())):
                        res[k].append(1 / (1 + np.exp(-(W_NOW[0] + W_NOW[1] * np.log10(s + 1e-3)))))
            print(v, pair, post, "places per side", int(a.sum()), int(b.sum()), "| mean chance:", " ; ".join(f"{k} {np.mean(x):.2f}" for k, x in res.items()), "| share of floor at 0.5+:", " ; ".join(f"{k} {np.mean(np.array(x) >= .5):.2f}" for k, x in res.items()))
