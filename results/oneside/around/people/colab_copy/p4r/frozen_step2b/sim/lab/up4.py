"""Version 4 of the wall rule for the upper floor (simulated). lines_up.py with three things that only hold on the ground taken out or changed:
 1 no plot wall upstairs: it ends 2 to 3 m up and the antennas stand at 5.5 m or more, so the two-trip and three-trip bands (lines.TRIPS) and the copies one plot-wall gap deeper (GAP) are not predicted
 2 a side votes against a wall only when the wall is within REACH of it; through more house than that, hearing nothing says nothing
 3 what the other two sides hear at the same depth and antenna height is an echo from outside (the ground) and joins the background of this villa
 4 thresholds TX (walls facing the street) and TY (walls running away from it), a stronger line needed at 5.0 to 5.3 m, no line beside a stronger one: all chosen on G41 to G46 and G101 to G109
Usage: VILLA=G41 HARD=1 python up4.py share <soft> <folder>              this villa's share of marks per side, for the background
       python up4.py table <folder> <out.npz> [villa to leave out]
       VILLA=G41 HARD=1 python up4.py score <street maps> <strict> <soft> <table.npz>          one JSON line
       ... save ... <table.npz> <out.npz>          the marks themselves (x: walls facing the street, y: walls running away), as (along, across) in house coordinates
Tuning: up4.py cache, then up4_tune.py."""
import sys, os, json, glob, itertools
import numpy as np, house_plan3 as H3
sys.modules["house_plan"] = H3
import lines as L
P, A = L.P, L.A; SIDES = ("west", "east", "back", "front")
REACH, TX, TY = float(os.environ.get("REACH", 7)), float(os.environ.get("TX", 300)), float(os.environ.get("TY", 200))
BAND = (5.0, 5.3); BANDEV = float(os.environ.get("BANDEV", 600))        # leftover of the ground echoes: nearly the same depth from every side in 9 of 15 practice villas; a line there must be this strong or be heard from the far side too


def table(folder, out=None, skip="", pct=75):
    T = {}
    for f in sorted(glob.glob(folder + "/*.npz")):
        v, s = os.path.basename(f)[:-4].split("_")
        if v == skip or s == "front": continue
        z = np.load(f)
        for k in z.files: T.setdefault(k, []).append(np.pad(z[k][:220].astype(float), (0, max(0, 220 - len(z[k]))), constant_values=np.nan))
    T = {k: np.nan_to_num(np.nanpercentile(np.array(q), pct, 0)) for k, q in T.items()}
    if out: np.savez(out, **T)
    return T


class Tab(dict):                                                       # looks like the npz lines.py expects
    files = property(lambda s: list(s.keys()))


def common(sh, s, spread=1):
    """Share of the walk with a mark, per antenna height and depth, that every other side has as well: the same depth from all sides is an echo from outside (ground, plot wall), not an inner wall."""
    o = [t for t in sh if t != s and t != "front"]; out = {}
    for a in sh[o[0]] if len(o) > 1 else []:
        g = []
        for t in o:
            q = np.pad(sh[t][a][:220].astype(float), (0, max(0, 220 - len(sh[t][a])))); g.append(np.max([np.roll(q, k) for k in range(-spread, spread + 1)], 0))
        out[a] = np.min(g, 0)
    return out


def setup(plotwall=False):
    """Switch the plot-wall rules on or off; returns the old values."""
    old = L.TRIPS, P.GAP
    if not plotwall: L.TRIPS, P.GAP = [], 99.0
    return old


def lines4(E, p, q, D0, th, reach):
    """lines.side_lines with the far side's vote against a wall only inside its reach."""
    E = {s: E[s] for s in (p, q) if E.get(s) is not None}; out = []
    for s, e in E.items():
        ny = e.shape[1]; at = (np.arange(ny) + .5) * L.DY; own = np.abs(P.along(s, np.c_[np.zeros(ny), at])[:, 1]); o = [(t, E[t]) for t in E if t != s]
        ax = "x" if s in ("front", "back") else "y"; m = P.along(s, D0[ax]) if len(D0[ax]) else np.zeros((0, 2)); known = []
        for y in np.unique(np.round(m[:, 1], 1)):
            k = np.abs(m[:, 1] - y) < .08
            if k.sum() * P.XB > 1: x = m[k, 0] / L.DX; known.append((1e9, float(np.median(m[k, 1])), int(x.min()), int(x.max()) + 1))
        for v, j, a, b in L.real_lines(e, own, 15.0, known):
            if (b - a) * L.DX < L.LEAST: continue
            f = 0.0
            if o: t, g = o[0]; f = max(g[a:b, (j + k) % ny].sum() for k in (-2, -1, 0, 1, 2)); far = abs(P.along(t, np.array([[0.0, at[j]]]))[0, 1]); f = f if f > 0 else (L.VETO * f if far <= reach else 0.0)
            if any(lo < own[j] < hi and v < n * L.NEED for (lo, hi), n in zip(L.TRIPS, (2, 1))) and f < L.FARM: continue
            if BAND[0] < own[j] < BAND[1] and v < BANDEV and f < L.FARM: continue
            if v + f >= th: out.append((v + f, j, a, b))
    return out


TWIN = float(os.environ.get("TWIN", 0.5))


def twins(K, times=1.5):
    """Drop a line that runs beside a clearly stronger one, closer than TWIN m over most of its length: the shadow of the same wall in the imager. LIMIT: two real walls that close (a shaft) become one."""
    K = sorted(K, reverse=True); return [k for i, k in enumerate(K) if not any(q[0] > times * k[0] and .15 < abs(q[1] - k[1]) * L.DY < TWIN and min(q[3], k[3]) - max(q[2], k[2]) > .5 * (k[3] - k[2]) for q in K[:i])]


def plan(E, D0, tx, ty, reach):
    D = dict(D0)
    for ax, (p, q), th, use in (("x", ("front", "back"), tx, ("back",)), ("y", ("west", "east"), ty, ("west", "east"))):
        dep = A.DEPTH if ax == "x" else A.W; m = L.marks(twins(lines4({s: E.get(s) for s in use}, p, q, D0, th, reach))); m = m[(m[:, 1] > .35) & (m[:, 1] < dep - .35)] if len(m) else m; D[ax] = P.merge([D0[ax], m])
    return D


def evid(soft, tab, sh, D0, spread=1):
    """Evidence of the three sides, each against the learned background and what the other sides of this villa share."""
    out = {}
    for s in ("west", "east", "back"):
        c = common(sh, s, spread) if spread >= 0 else {}; L.TAB = Tab({a: np.maximum(tab[a], c.get(a, 0)) for a in tab}); out[s] = L.evidence(soft, s, 1, D0)
    return out


def full(front, strict, soft, tab, tx=None, ty=None, reach=None):
    """The whole upstairs plan of one villa from its maps. front: folder of street maps (not used upstairs, kept so the call looks like the older rules)."""
    setup(); L.H = H3; L.TAB = Tab({}); D0 = H3.plan(front, strict, 1); sh = {s: {round(a, 2): g.mean(0) for a, g in (L.hits(soft, s, 1) or {}).items()} for s in ("west", "east", "back")}
    sh = {s: {f"{a:.2f}": q for a, q in d.items()} for s, d in sh.items() if d}; return plan(evid(soft, tab, sh, D0), D0, tx or TX, ty or TY, reach or REACH), D0


def line(D, **k): return json.dumps(dict(status="simulated", villa=os.environ["VILLA"], floor=1, **k, R={a: H3.score(d, "x" if a == "street" else a, 1) for a, d in D.items()}))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "share":
        for s in SIDES:
            G = L.hits(sys.argv[2], s, 1)
            if G: np.savez(f"{sys.argv[3]}/{os.environ['VILLA']}_{s}.npz", **{f"{k:.2f}": g.mean(0) for k, g in G.items()})
    elif c == "cache":                                                 # everything slow, once per villa, for tuning: both strict plans and the marks grids that go with them
        out = {}
        for tag, wall in (("old", True), ("new", False)):
            keep = L.TRIPS, P.GAP; setup(wall); L.H = H3; D0 = H3.plan(*sys.argv[2:4], 1); L.TRIPS, P.GAP = keep
            for k, d in D0.items(): out[f"{tag}|plan|{k}"] = d
            for s in SIDES:
                G = L.hits(sys.argv[4], s, 1, D0)
                for a, g in (G or {}).items(): out[f"{tag}|{s}|{a}"] = np.packbits(g); out[f"{tag}|{s}|{a}|n"] = np.array(g.shape)
        np.savez(f"{sys.argv[5]}/{os.environ['VILLA']}.npz", **out)
        for s in SIDES:
            G = L.hits(sys.argv[4], s, 1)
            if G: np.savez(f"{sys.argv[5]}/share/{os.environ['VILLA']}_{s}.npz", **{f"{k:.2f}": g.mean(0) for k, g in G.items()})
    elif c == "table": table(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else ""); print("table written")
    elif c == "score": print(line(full(*sys.argv[2:5], dict(np.load(sys.argv[5])))[0], rule="up4"))
    elif c == "save": D, _ = full(*sys.argv[2:5], dict(np.load(sys.argv[5]))); np.savez(sys.argv[6], x=D["x"], y=D["y"])
