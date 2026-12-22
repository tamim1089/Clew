"""P1: what are the false marks that stay when the exact outside is removed (allowed distance, G502, four sides, simulated, 1 microwatt noise)? Named by depth only.
yard copy: true wall depth p plus g (garden wall) or n (neighbour), the path inner wall, yard wall, house wall. inside copy: p + q or 2p, and q - p. Chance level: the same names with g and n replaced by 200 random distances between 1.5 and 6.5 m."""
import sys; from claude_p1_score4 import *
rng2 = np.random.default_rng(5); tot = {}
for kind in sys.argv[1:]:
    A_ = {"yard": 0., "inside": 0., "mirror": 0., "rest": 0., "true": 0., "doorway": 0.}; ch = []; ex = []
    for s in ("west", "east", "back", "front"):
        x, d, M = (contact(s, "") if kind == "contact" else yard(s, "raw" if kind == "raw" else "fair_hollow")); ax = "x" if s in ("back", "front") else "y"; L, Lc = (15., Dp) if ax == "x" else (Dp, 15.); pl = dict(west=lambda u: u, east=lambda u: 15. - u, back=lambda u: Dp - u, front=lambda u: u)[s]
        A = np.nan_to_num(M, nan=-999.); k = (d > .6) & (d < Lc - .6); A[:, ~k] = -999.; A[(x < .5) | (x > L - .5)] = -999.; pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900); T = np.nanmedian(M[:, k]) + float(os.environ.get("OVER", "30")); i, j = np.nonzero(pk & (A > T))
        W = [w for w in WL if w["axis"] == ax]; P = np.array([pl(w["at"]) for w in W]); IN = np.array([(x > w["a"]) & (x < w["b"]) for w in W]); DR = np.array([near(x, w["doors"], .3) for w in W]); yd = [y for y in (GAP[s], NB[s]) if y]; far = np.array([(IN & (P[:, None] < p - .02)).sum(0) for p in P]) * .06
        def names(yy):
            out = []
            for a, b in zip(i, j):
                p = (P + far[:, a])[IN[:, a]]; dd = d[b]; hit = lambda c, t=.15: len(c) and np.min(np.abs(np.asarray(c) - dd)) <= t
                if hit(p, .3): out.append("doorway" if DR[IN[:, a]][np.argmin(np.abs(p - dd)), a] else "true")
                elif hit([y - dO for y in yd]): out.append("mirror")
                elif hit([q + y for q in p for y in yy]): out.append("yard")
                elif hit([q + r for q in p for r in p] + [abs(q - r) for q in p for r in p if q != r]): out.append("inside")
                else: out.append("rest")
            return out
        N = names(yd)
        for z in N: A_[z] += .1
        ch.append([sum(z == "yard" for z in names(rng2.uniform(1.5, 6.5, len(yd)))) * .1 for _ in range(200)])
        ex += [(s, round(float(d[b]), 1)) for a, b, z in zip(i, j, N) if z == "rest"]
    c = np.sum(ch, 0); top = {}
    for e in ex: top[e] = top.get(e, 0) + .1
    print(f"{kind}: metres of marks {os.environ.get("OVER", "30")} dB over the middle level {({q: round(v, 1) for q, v in A_.items()})} | yard copies by chance {c.mean():.1f} m, 95 % of draws under {np.percentile(c, 95):.1f} m, share of draws as high {np.mean(c >= A_['yard']):.3f} | biggest unnamed: {[(q, round(v, 1)) for q, v in sorted(top.items(), key=lambda q: -q[1])[:7]]}", flush=True)
