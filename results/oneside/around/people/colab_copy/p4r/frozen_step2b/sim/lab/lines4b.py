"""Version 5 of the ground floor wall rule (simulated): lines4.py with two changes, src (nearest depth of a wall that can be the source of a copy, was 2.3 m) and dense (the gap rule compares evidence per step, not in total). Same idea as lines.py (add marks along a whole line before deciding), working from the files of lines4_cache.py."""
import os, sys, json, glob
import numpy as np, tidy as Y
DX, DY = 0.1, 0.05; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SOFT = ROOT + "/data/err/soft0"; CACHE = ROOT + "/data/err/v4/cache"
KINDS = dict(west=("west", "westfoot"), east=("east", "eastfoot"), back=("back", "backfoot"), front=("boom",)); OPP = dict(west="east", east="west", back="front", front="back")
PRACTICE = [f"G{i}" for i in (*range(41, 47), *range(101, 121))]


class Villa:
    def __init__(s, v, cache=CACHE):
        z = np.load(f"{cache}/{v}.npz"); s.m = json.loads(str(z["meta"])); s.v = v; s.W, s.DEPTH, s.DIST, s.C, s.GAP = (s.m[k] for k in ("W", "DEPTH", "DIST", "C", "GAP")); s.T = s.m["T"]; s.D0 = dict(x=z["x0"], y=z["y0"]); s.D3 = dict(x=z["x3"], y=z["y3"]); s.G = {}
        for side, ks in KINDS.items():
            g = {}
            for k in ks:
                f = f"{SOFT}/spray_{v}_h_{k}_cf0.3_rep.bin"
                if not os.path.exists(f): continue
                c = f"{cache}/grid_{v}_{k}.npz"                                      # kept, because building it is slow
                if not os.path.exists(c): q = s.grid(np.fromfile(f, np.float32).reshape(-1, 5), side); np.savez_compressed(c, **{f"{a:.2f}": x for a, x in q.items()})
                with np.load(c) as z: g.update({float(a): z[a] for a in z.files})
            if g: s.G[side] = g

    def size(s, side): return (s.W, s.DEPTH) if side in ("back", "front") else (s.DEPTH, s.W)

    def across(s, side, own): return {"west": own, "front": own, "east": s.W - own, "back": s.DEPTH - own}[side]            # own depth <-> house coordinate, its own inverse

    def undo(s, d, side):
        """As lines.undo: the delay of accepted walls in front is taken off."""
        q = s.D0["x" if side in ("back", "front") else "y"]; e = d.copy(); o = s.across(side, q[:, 1]) if len(q) else np.zeros(0); st = np.floor(d[:, 0] / DX)
        for i in np.unique(st):
            k = np.flatnonzero(st == i); y = np.sort(o[np.abs(q[:, 0] - (i + .5) * DX) < DX]) if len(o) else o; y = y[np.r_[True, np.diff(y) > .3]] if len(y) else y
            e[k, 1] = d[k, 1] - s.m["WALL_DY"] * (sum((d[k, 1] > p + .3).astype(int) for p in y) if len(y) else 0)
        return e

    def grid(s, d, side, shift=True):
        w, D = s.size(side); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .2) & (d[:, 1] < D - .3)]; z = np.round(d[:, 2], 2); e = s.undo(d, side); nx, ny = int(np.ceil(w / DX)), int(np.ceil(D / DY)); out = {}
        for a in np.unique(z):
            k = z == a; g = np.zeros((nx, ny), bool); i, j = (e[k, 0] / DX).astype(int).clip(0, nx - 1), np.floor(e[k, 1] / DY).astype(int)
            for q in (-1, 0, 1): ok = (j + q >= 0) & (j + q < ny); g[i[ok], (j + q)[ok]] = True
            out[round(float(a), 2)] = g
        return out


def shares(L):
    """{side group: {antenna height: [share of length with a mark by depth, one per scan]}}; west, east and back share a table, the street front has its own."""
    T = {}
    for V in L:
        for side, g in V.G.items():
            for a, q in g.items(): T.setdefault("front" if side == "front" else "side", {}).setdefault(a, []).append((V.v, np.pad(q.mean(0)[:240], (0, max(0, 240 - q.shape[1])), constant_values=np.nan)))
    return T


def table(T, skip=None, pct=75): return {s: {a: np.nan_to_num(np.nanpercentile(np.array([q for v, q in r if v != skip]), pct, 0)) for a, r in t.items()} for s, t in T.items()}


def per_height(V, side, tab, P1=.5, CLIP=.03, DULL=.3, cap=None):
    """{antenna height: log odds (step, own depth)}."""
    out = {}
    for a, G in V.G[side].items():
        ny = G.shape[1]; y = np.arange(ny); sh = G.mean(0); cs = np.array([np.median(sh[(np.abs(y - c) * DY > .15) & (np.abs(y - c) * DY < 1.2)]) for c in y]); b = np.zeros(ny); t = tab["front" if side == "front" else "side"].get(a)
        if t is not None: b[:min(ny, 240)] = t[:ny]
        p0 = np.maximum(cs.clip(CLIP, .45), b); dull = p0 > DULL; p0 = np.minimum(p0, .8); p1 = np.maximum(P1, p0 + .15); e = np.where(G, np.log(p1 / p0), np.log((1 - p1) / (1 - p0))); e[:, dull] = 0
        own = (y + .5) * DY; e[:, (own < .5) | (own > V.size(side)[1] - .6)] = 0; out[a] = e
    return out


HTS = (0.0, 3.3, 3.6, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0)


def tilt(V, side, E, j, a, b, near=.35):
    """(evidence of the flat line, best evidence of something at a fixed height, that height, its depth) over the steps a to b. Its echo moves with the antenna: depth = hypot(DIST + y, z - h) - DIST."""
    z = np.array(sorted(E)); S = np.array([E[q][a:b].sum(0) for q in z]); ny = S.shape[1]; flat = max(S[:, k].sum() for k in range(max(j - 1, 0), min(j + 2, ny))); best = (-1e9, 0, 0); own = (j + .5) * DY
    for h in HTS:
        for y in np.arange(.3, own + .5, DY):
            d = np.hypot(V.DIST + y, z - h) - V.DIST
            if abs(np.median(d[z > 1.9]) - own) > near: continue
            k = np.floor(d / DY).astype(int); ok = k < ny; s = S[np.flatnonzero(ok), k[ok]].sum()
            if s > best[0]: best = (float(s), h, round(float(y), 2))
    return float(flat), *best


TRIPS = [(3.6, 3.93, 1), (5.7, 5.93, 1)]; NEED, FARM, VETO, NEAR, WEAK, BTOL, SEP, LEAST = 800, 100, .3, 2.3, .3, .18, .35, 1.0      # as lines.py


def best_run(e):
    c = np.r_[0, np.cumsum(e)]; lo = np.minimum.accumulate(c); b = int(np.argmax(c - lo)); return float(c[b] - lo[b]), int(np.argmin(c[:b + 1])), b


def stretches(Es, th):
    """Best stretches of every line over several evidence maps (one per assumed hit rate), strongest first, no two within SEP m over the same steps."""
    S = []
    for E in Es:
        for j in range(E.shape[1]):
            e = E[:, j].copy()
            for _ in range(6):
                v, a, b = best_run(e)
                if v < th: break
                S.append((v, j, a, b)); e[a:b] = -1e6
    S.sort(reverse=True); keep = []
    for v, j, a, b in S:
        free = np.ones(b - a, bool)
        for _, k, p, q in keep:
            if abs(k - j) * DY < SEP: free[max(p - a, 0):max(q - a, 0)] = False
        f = np.flatnonzero(free)
        for r in np.split(f, np.flatnonzero(np.diff(f) > 1) + 1):
            if len(r) * DX >= LEAST and (len(r) == b - a or max(E[a + r[0]:a + r[-1] + 1, j].sum() for E in Es) >= th): keep.append((v, j, a + int(r[0]), a + int(r[-1]) + 1))
    return keep


def real_lines(S, known, V, src=NEAR):
    """lines.real_lines: drops lines where a nearer strong one must repeat."""
    S = sorted(S, key=lambda s: s[1]); keep = []
    for v, j, a, b in S:
        y = (j + .5) * DY; hide = np.zeros(b - a, bool)
        for w, o, p, q in [(w, (k + .5) * DY, p, q) for w, k, p, q in S] + known:
            if src <= o < y - .3 and w >= WEAK * v * min(1, (min(b, q) - max(a, p)) / (b - a)) and min(abs(y - o - V.GAP), abs(y - 2 * o + V.C), abs(y - 2 * o)) <= BTOL: hide[max(p - a, 0):max(q - a, 0)] = True
        if y >= NEAR and hide.mean() < .5: keep.append((v, j, a, b))
    return keep


def flip(V, side, E):
    """Evidence of a side by house coordinate cells."""
    ny = E.shape[1]; at = V.across(side, (np.arange(ny) + .5) * DY); F = np.zeros_like(E); j = np.floor(at / DY + 1e-6).astype(int); ok = (j >= 0) & (j < ny); F[:, j[ok]] = E[:, ok]; return F


LOG = None
BASE = dict(th=300., foot=0., front=0, p1=(.5,), tilt=0., grow=0., reach=99., clip=.03, cap=99., vmin=15., th1=0., floor=0., gap=0., dens=0., src=1.5, dense=1, need=800., frontmax=99., uni=0.)


def evidence(V, tab, o):
    """{side: [evidence map by own depth, one per hit rate]} and the per height maps of the first hit rate."""
    out, per = {}, {}
    for side in V.G:
        if side == "front" and not o["front"]: continue
        for p1 in o["p1"]:
            E = per_height(V, side, tab, P1=p1, CLIP=o["clip"])
            if side == "front":
                for e in E.values(): e[:, int(o["frontmax"] / DY):] = 0                 # deeper than this every street line in practice was wrong, so it neither draws nor votes there
            if p1 == o["p1"][0]: per[side] = E
            out.setdefault(side, []).append(sum((o["foot"] if a < 1 else 1.) * e for a, e in E.items() if a > 1 or o["foot"]))
    return out, per


def plan(V, tab, o, ev=None):
    """New walls {axis: [[at, from, to, evidence], ...]} on top of the strict plan."""
    Es, per = ev or evidence(V, tab, o); out = {}
    for ax, pq in dict(x=("front", "back"), y=("west", "east")).items():
        out[ax] = []
        for s in pq:
            if s not in Es: continue
            t = OPP[s]; other = [flip(V, t, E) for E in Es[t]] if t in Es else []; q = V.D0[ax]; known = []; own = V.across(s, q[:, 1]) if len(q) else np.zeros(0)
            for y in np.unique(np.round(own, 1)):
                k = np.abs(own - y) < .08
                if k.sum() * .05 > 1: known.append((1e9, float(np.median(own[k])), int(q[k, 0].min() / DX), int(q[k, 0].max() / DX) + 1))
            for v, j, a, b in real_lines(stretches(Es[s], 15.), known, V, o['src']):
                y = (j + .5) * DY; at = float(V.across(s, y)); J = int(at / DY + 1e-6); f = max((E[a:b, (J + k) % E.shape[1]].sum() for E in other for k in (-2, -1, 0, 1, 2)), default=0.); F = f; f = min(f, o['cap'] * v); tot = v + (f if f > 0 else VETO * f if V.size(s)[1] - y <= o['reach'] else 0.)
                if v < o['vmin'] or F <= FARM and v < o['dens'] * (b - a) or tot < (o['th'] if F > FARM else max(o['th'], o['th1'])) or any(p < y < r and v < n * o['need'] for p, r, n in TRIPS) and f < FARM: continue
                if s == "front" and y > o["frontmax"]: continue
                if o["uni"]:                                                         # a wall runs from floor to ceiling: every group of antenna heights has to hear it
                    r = [np.mean([G[a:b, max(j - 2, 0):j + 3].any(1).mean() for h, G in V.G[s].items() if lo < h < hi]) for lo, hi in ((0, 1), (1.9, 2.4), (2.4, 3)) if any(lo < h < hi for h in V.G[s])]
                    if min(r) < o["uni"] * max(r): continue
                if o["floor"] and s != "front" and (b - a) * DX >= 2:
                    if max(foot_score(V, s, j, a, b), foot_score(V, t, int(V.across(t, at) / DY), a, b)) < o["floor"]: continue
                if o["tilt"]:
                    fl, ti, h, y0 = tilt(V, s, per[s], j, a, b)
                    if ti > o["tilt"] * fl and f < FARM: continue
                if o["grow"]:                                                        # next to a wall already found a weaker signal is enough: the line grows while its running evidence stays over -grow
                    e = np.max([E[:, j] for E in Es[s]], 0) + (np.max([np.max([E[:, (J + k) % E.shape[1]] for k in (-1, 0, 1)], 0) for E in other], 0) if other else 0)
                    c = np.cumsum(e[b:]); b2 = b + (int(np.argmax(c)) + 1 if len(c) and c.max() > o["grow"] else 0); c = np.cumsum(e[:a][::-1]); a2 = a - (int(np.argmax(c)) + 1 if len(c) and c.max() > o["grow"] else 0); a, b = a2, b2
                if .35 < at < V.size(s)[1] - .35: out[ax].append([at, a * DX, b * DX, tot]); LOG is not None and LOG.append((V.v, ax, s, y, at, a, b, v, f, j))
    return out


def foot_score(V, side, j, a, b):
    """floor_check.foot_score for one side: share of the line with marks at 0.35 to 0.65 m, less the middle share in front and behind."""
    g = [G for h, G in V.G.get(side, {}).items() if h < 1]
    if not g: return -1.
    M = np.mean(g, 0); n = M.shape[1]; near = [M[a:b, j + k].mean() for k in range(-4, 5) if 0 <= j + k < n]; far = [M[a:b, j + k].mean() for k in (*range(-14, -6), *range(7, 15)) if 0 <= j + k < n]
    return float(max(near) - np.median(far)) if near and far else -1.


def gap(R, new, G, dense=0):
    """Of two parallel lines closer than G m the one with less evidence loses the shared part. Lines of the strict map count as the strongest."""
    out = {}
    for ax in "xy":
        S = []
        for at, a, b, n in R[ax]: S.append([at, a, b, max([q[3] / ((q[2] - q[1]) / DX if dense else 1.) for q in new[ax] if abs(q[0] - at) <= .12 and min(b, q[2]) - max(a, q[1]) > .5 * (b - a)], default=1e6 + b - a), n])
        S.sort(key=lambda r: -r[3]); keep = []
        for at, a, b, e, n in S:
            g = np.arange(a, b, .05); free = np.ones(len(g), bool)
            for q in keep:
                if .02 < abs(q[0] - at) < G: free &= ~((g >= q[1] - .1) & (g <= q[2] + .1))
            f = np.flatnonzero(free)
            for r in (np.split(f, np.flatnonzero(np.diff(f) > 1) + 1) if len(f) else []):
                if len(r) * .05 >= min(1., .95 * (b - a)): keep.append([at, float(g[r[0]]), float(g[r[-1]] + .05), e, max(int(n * len(r) / len(g)), 1)])
        out[ax] = [[k[0], k[1], k[2], k[4]] for k in sorted(keep)]
    return out


def final(V, tab, o, ev=None, tidy=True):
    """The walls version 4 draws: {axis: [[at, from, to, marks], ...]}."""
    new = plan(V, tab, o, ev); R = merged(V, new); R = gap(R, new, o["gap"], o["dense"]) if o["gap"] else R; return Y.tidy(R, V.W, V.DEPTH)[0] if tidy else R


def merged(V, R):
    """Strict marks and new lines as runs, as lines.plan plus tidy.runs give them."""
    out = {}
    for ax in "xy":
        m = [np.c_[x := np.arange(a + .025, b, .05), np.full(len(x), at)] for at, a, b, _ in R[ax]]; d = np.concatenate([V.D0[ax]] + m); out[ax] = Y.runs(np.unique(np.round(d / [.05, .02]), axis=0) * [.05, .02]) if len(d) else []
    return out


def total(L, tabs, o, tidy=False, ev=None, show=False):
    q = {}
    for V in L:
        R = final(V, tabs[V.v], o, None if ev is None else ev[V.v], tidy); q[V.v] = Y.score(R, V.T)
    s = np.array(list(q.values())); m = f"shown {np.mean(s[:, 0] / s[:, 1]):.3f}, wrong {s[:, 3].sum():.1f} of {s[:, 2].sum():.0f} m ({s[:, 3].sum() / s[:, 2].sum():.3f})"
    if show: m += "  " + " ".join(f"{v}:{x[0] / x[1]:.2f}/{x[3]:.1f}" for v, x in q.items())
    return m
