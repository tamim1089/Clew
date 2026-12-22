"""What the plot wall's distance does to version 3 (simulated). Same rule, three ways to know the echo bands:
frozen  as tested: bands and background table for a plot wall 2.0 m away
shift   GAP measured with a tape: the bands move by 1, 2 and 3 times (GAP - 2.0 m), the table's bands with them
self    no distance needed: the background is the middle of this house's own three sides at the same own depth and antenna height (a bounce is on all three sides, a wall is not); the bands TRIPS are switched off
Usage: VILLA=G113 HARD=1 FOOT=0 GAP=2.5 python audit4_gapscore.py <street> <strict> <soft> [modes]    one JSON line per mode"""
import os, sys, json
import numpy as np, lines as L, tidy as Y
P, A, H = L.P, L.A, L.H; g = float(os.environ.get("GAP", 2.0)); dl = g - 2.0; T0 = {float(k): L.TAB[k] for k in L.TAB.files}; keep = (P.GAP, L.TRIPS, L.NEAR, L.TAB)
def real2(E, own, th, known=()):
    """lines.real_lines, but a line in front of NEAR, which is never drawn, still explains its copies."""
    S = sorted(L.stretches(E, th), key=lambda s: own[s[1]]); keep = []
    for v, j, a, b in S:
        y = own[j]; hide = np.zeros(b - a, bool)
        for w, o, p, q in [(w, own[k], p, q) for w, k, p, q in S] + list(known):
            if 1.0 <= o < y - .3 and w >= L.WEAK * v * min(1, (min(b, q) - max(a, p)) / (b - a)) and min(abs(y - o - P.GAP), abs(y - 2 * o + P.C), abs(y - 2 * o)) <= L.BTOL: hide[max(p - a, 0):max(q - a, 0)] = True
        if y >= L.NEAR and hide.mean() < .5: keep.append((v, j, a, b))
    return keep
R0 = L.real_lines
class Tab(dict):
    files = property(lambda s: list(s))
def shifted():
    out = Tab()
    for k, q in T0.items():
        n = np.arange(len(q)); y = (n + .5) * .05; r = q.copy(); segs = [(1.55, 2.5, 1), (3.6, 4.35, 2), (5.6, 6.0, 3)]
        for a, b, _ in segs: r[(y > a) & (y < b)] = 0
        for a, b, m in segs: i = n[(y > a) & (y < b)]; j = i + int(round(m * dl / .05)); ok = j < len(q); r[j[ok]] = np.maximum(r[j[ok]], q[i[ok]])
        out[f"{k:.2f}"] = r
    return out
def own(soft, D0):
    G = {s: L.hits(soft, s, 0, D0) for s in ("west", "east", "back")}; G = {s: q for s, q in G.items() if q}; out = Tab()
    for a in sorted({a for q in G.values() for a in q}):
        m = np.array([np.pad(q[a].mean(0)[:220], (0, max(0, 220 - q[a].shape[1])), constant_values=np.nan) for q in G.values() if a in q]); out[f"{a:.2f}"] = np.nan_to_num(np.nanmedian(m, 0)) if len(m) > 2 else np.nan_to_num(m.min(0))
    return out
fr, st, so = sys.argv[1:4]
for mode in (sys.argv[4] if len(sys.argv) > 4 else "frozen,shift,self").split(","):
    P.GAP, L.TRIPS, L.NEAR, L.TAB = keep; L.real_lines = R0; two = mode.endswith('2'); mode0 = mode; mode = mode.rstrip('2')
    if mode != "frozen": P.GAP = g; L.NEAR = g + .3; L.TRIPS = [(2 * g - .4, 2 * g - .07), (3 * g - .3, 3 * g - .07)]
    if two: L.NEAR = g + .2; L.real_lines = real2
    if mode == "shift": L.TAB = shifted()
    if mode == "self": L.TAB = own(so, H.plan(fr, st, 0)); L.TRIPS = []
    if mode == "selftrips": L.TAB = own(so, H.plan(fr, st, 0))
    D = L.plan(fr, st, so, L.TH, 0); R = {a: Y.runs(D[a]) for a in "xy"}; print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], gap=g, mode=mode0, R={a: H.score(D[a], a) for a in "xy"}, metres=[round(float(q), 1) for q in Y.score(R, {a: [(t, sp) for _, t, sp in P.truth(a)] for a in "xy"})], runs={a: [[round(q, 2) for q in r[:3]] for r in R[a]] for a in "xy"})), flush=True)
