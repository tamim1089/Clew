"""Do two walls that stand close survive the merging of doubles in up5.py? (simulated, made-up pairs) The evidence of a found wall upstairs is copied G m further in, at full and at 0.3 strength; counted is how often both lines are drawn, each within 0.15 m. Only the drawing rule is tested, not whether the radar hears the second wall. Also prints the metres drawn twice (two lines under 0.6 m apart).
Usage: VILLA=G41 HARD=1 python up5_close.py <cache folder>"""
import sys, json, numpy as np, up5 as M, lines4_close as C
L, P = M.L, M.P
SET = (200, 150, 0, .35)


def twice(R):
    """As lines4_close.twice, but the same wall found from two sides at the same depth (0.12 m or less apart) is one line on the plan."""
    return sum((C.on([(q[1], q[2])]) & C.on([(r[1], r[2])])).sum() * .05 for a in "xy" for i, q in enumerate(R[a]) for r in R[a][i + 1:] if .12 < abs(q[0] - r[0]) < .6)


def segs(K): return {a: [((j + .5) * L.DY, p * L.DX, q * L.DX) for _, j, p, q in K[a]] for a in "xy"}


V = M.Villa(sys.argv[1], "all", True); K = M.lines(V, *SET); K1 = M.feet(V, M.cut(V, K, 20), 0); E0 = {s: e.copy() for s, e in V.E.items() if e is not None}; F = {}
if len(sys.argv) > 2: print(json.dumps(dict(status="simulated", villa=M.v, both={}, twice_m=round(float(twice(segs(K1))), 1), drawn_m=round(sum(q[2] - q[1] for a in "xy" for q in segs(K1)[a]), 1), where=[(a, round(q[0], 2), round(r[0], 2), round(min(q[2], r[2]) - max(q[1], r[1]), 1)) for a in "xy" for i, q in enumerate(segs(K1)[a]) for r in segs(K1)[a][i + 1:] if .12 < abs(q[0] - r[0]) < .6 and min(q[2], r[2]) - max(q[1], r[1]) > .3]))); sys.exit()
for ax, sd in (("x", ("front", "back")), ("y", ("west", "east"))):
    for t, j, a, b in K[ax]:
        for g in (.4, .5, .6, .8, 1., 1.5):
            for w in (1., .3):
                k = int(round(g / L.DY)); n = next(iter(E0.values())).shape[1] if ax == "x" else E0["west"].shape[1]; n = E0[[s for s in sd if s in E0][0]].shape[1]; to = j + k if j + k < n - 8 else j - k
                if not 8 <= to < n - 8 or any(abs(q[1] - to) * L.DY < .5 and q[1] != j for q in K[ax]): continue
                for s in sd:
                    if s in E0:
                        e = E0[s].copy(); d = np.arange(-2, 3); e[a:b, to + d] = np.maximum(e[a:b, to + d], w * E0[s][a:b, j + d]); V.E[s] = e
                R = M.lines(V, *SET)[ax]; hit = lambda c: any(abs(q[1] - c) * L.DY <= .15 and min(q[3], b) - max(q[2], a) > .5 * (b - a) for q in R); f = F.setdefault(f"{g} m, {w}", [0, 0]); f[0] += bool(hit(j) and hit(to)); f[1] += 1; V.E.update({s: E0[s] for s in sd if s in E0})
print(json.dumps(dict(status="simulated, made-up pairs", villa=M.v, both=F, twice_m=round(float(twice(segs(K1))), 1), drawn_m=round(sum(q[2] - q[1] for a in "xy" for q in segs(K1)[a]), 1))))
