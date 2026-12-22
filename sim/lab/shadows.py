"""Furniture by its shadow. Simulated. FROZEN 2026-12-22 for G101 to G120 (time and hash in results/oneside/around/PREDICTIONS_G101_G120.md). At 0.35 to 0.65 m height a sofa or bed hardly echoes, but the wall behind it goes dark. For every side and every 0.1 m of the walk:
the deepest found wall that is seen proves the way to it is EMPTY; the next found wall, if it should be there and is dark, means something stands between the two (SHADOW).
A dark stretch that the opposite side also sees dark is a doorway, not a shadow. Furniture = cells never proven empty, in shadow from a side walk AND from a street or back walk.
Only walls the plan found are used, nothing from the villa's truth. Usage: VILLA=G41 HARD=1 python shadows.py <street maps> <side maps>     one JSON line
env MIN (smallest side, m), MAX (largest side, m), REFT (echo under this share of the wall's own = dark), ONE=1 (also boxes in shadow from one direction only, if an echo stands there)"""
import os, sys, json
import numpy as np, house_plan as H, doors as DR, furniture as FU
from scipy import ndimage as ND
P, A, V = H.P, H.A, H.V; G = 0.1; MIN, MAX, REFT = (float(os.environ.get(k, d)) for k, d in (("MIN", 0.4), ("MAX", 3.4), ("REFT", 0.6)))
OPP = dict(west="east", east="west", back="front", front="back")


def profile(folder, side, at, runs):
    """Echo at foot height along one found wall, as a share of its own middle value; nan where the plan has no wall; None if this side hardly sees it."""
    d = DR.low(folder, side)
    if d is None: return None
    ax = "x" if side in ("back", "front") else "y"; far = A.DEPTH if ax == "x" else A.W; end = A.W if ax == "x" else A.DEPTH; dep = at if side in ("front", "west") else far - at
    g = np.arange(G / 2, end, G); d = d[np.abs(d[:, 1] - dep) < 0.12]; c = np.array([d[np.abs(d[:, 0] - x) < 0.1][:, 3].max(initial=0) for x in g]); wall = np.zeros(len(g), bool)
    for a, b in runs: wall |= (g > a) & (g < b)
    if wall.sum() < 8 or (c[wall] > 0).mean() < 0.35: return None
    r = c / np.median(c[wall & (c > 0)]); r[~wall] = np.nan; return dep, r


def walls(found, ax):
    out = []
    for at, q in DR.lines(found[ax]):
        l = np.sort(q[:, 0]); s = np.split(l, np.flatnonzero(np.diff(l) > 1.9) + 1); out.append((at, [(float(k[0]), float(k[-1])) for k in s if k[-1] - k[0] > 0.8]))       # gaps up to a door width are bridged
    return [w for w in out if w[1]]


def maps(front, sides):
    F = H.plan(front, sides, 0); nx, ny = int(A.W / G), int(A.DEPTH / G); empty = np.zeros((nx, ny), int); shade = dict(x=np.zeros((nx, ny), bool), y=np.zeros((nx, ny), bool))
    for ax in "xy":
        W = walls(F, ax); S = ("back", "front") if ax == "x" else ("west", "east"); n = nx if ax == "x" else ny; m = ny if ax == "x" else nx
        pr = {(s, i): profile(sides, s, at, runs) for s in S for i, (at, runs) in enumerate(W)}
        for s in S:
            L = sorted((pr[s, i][0], i) for i in range(len(W)) if pr[s, i]); near = lambda dep: int(round(dep / G)); flip = s in ("back", "east")
            for l in range(n):
                deep = 0.0; dark = None
                for dep, i in L:
                    r = pr[s, i][1]; v = r[l] if l < len(r) else np.nan
                    if np.isnan(v): continue
                    if v >= REFT: deep, dark = dep, None
                    elif dark is None: dark = (dep, i)
                a, b = near(deep), near(dark[0]) if dark else 0; k = slice(0, a); line = np.zeros(m, bool); line[k] = True; cell = np.zeros(m, bool)
                if dark:
                    o = pr.get((OPP[s], dark[1])); door = o is not None and not np.isnan(o[1][l]) and o[1][l] < REFT             # dark from both sides: a doorway
                    if not door: cell[a:b] = True
                if flip: line, cell = line[::-1], cell[::-1]
                if ax == "x": empty[l] += line; shade["x"][l] |= cell
                else: empty[:, l] += line; shade["y"][:, l] |= cell
    return F, empty, shade


def boxes(front, sides):
    F, empty, shade = maps(front, sides); M = shade["x"] & shade["y"] & (empty == 0); M = ND.binary_opening(M, np.ones((3, 3))); lab, n = ND.label(M); out = []
    for k, sl in enumerate(ND.find_objects(lab), 1):
        x0, x1, y0, y1 = sl[0].start * G, sl[0].stop * G, sl[1].start * G, sl[1].stop * G; a = (lab[sl] == k).sum() * G * G
        if min(x1 - x0, y1 - y0) >= MIN and max(x1 - x0, y1 - y0) <= MAX: out.append(dict(box=[round(q, 2) for q in (x0, x1, y0, y1)], fill=round(float(a / ((x1 - x0) * (y1 - y0))), 2)))
    return out, float((empty > 0).mean()), empty, shade


def truth_check(empty):
    """How often is a cell the radar calls empty really covered by furniture (0.3 m or taller)?"""
    T = np.zeros(empty.shape, bool)
    for f in V.FURNITURE:
        b = f["box"]
        if "door" in f["name"] or b[4] >= 0.6 or b[5] < 0.3 or b[2] <= 0: continue
        T[int(b[0] / G):int(np.ceil(b[1] / G)), int(b[2] / G):int(np.ceil(b[3] / G))] = True
    e = empty > 0; return dict(empty_share=round(float(e.mean()), 3), empty_wrong=round(float(T[e].mean()) if e.any() else 0, 4), furniture_share=round(float(T.mean()), 4))


def extra(front, sides, blobs):
    """Shadow boxes that no echo block already marks, and the floor proven clear."""
    B, _, empty, _ = boxes(front, sides); hit = lambda p, q: min(p[1], q[1]) > max(p[0], q[0]) and min(p[3], q[3]) > max(p[2], q[2])
    return [b for b in B if not any(hit(b["box"], e["box"]) for e in blobs)], empty > 0


if __name__ == "__main__":
    if os.environ.get("BOTH"):                      # echo blocks and shadow boxes together: the rule for the page
        E = FU.blobs(*sys.argv[1:3]); N, clear = extra(*sys.argv[1:3], E); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], echo=FU.score(E), new=FU.score(N), both=FU.score(E + N), **truth_check(clear.astype(int)), N=N))); sys.exit()
    B, _, empty, shade = boxes(*sys.argv[1:3]); print(json.dumps(dict(status="simulated", villa=os.environ["VILLA"], **FU.score(B), **truth_check(empty), B=B)))
    if os.environ.get("SAVE"): np.savez(os.environ["SAVE"], empty=empty, sx=shade["x"], sy=shade["y"])
